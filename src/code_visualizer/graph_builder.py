"""
Dependency graph construction using NetworkX.

Consumes :class:`ParsedModule` objects produced by the parser and
builds a directed graph where nodes represent modules, classes, and
functions, and edges represent imports, inheritance, and calls.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional

import networkx as nx

from .parser import ParsedClass, ParsedFunction, ParsedModule


NODE_TYPE_MODULE = "module"
NODE_TYPE_CLASS = "class"
NODE_TYPE_FUNCTION = "function"


@dataclass
class NodeKind:
    id: str
    label: str
    type: str


class DependencyGraphBuilder:
    """Builds a :class:`networkx.DiGraph` from parsed modules."""

    def build(
        self,
        modules: Iterable[ParsedModule],
        max_depth: Optional[int] = None,
    ) -> nx.DiGraph:
        graph = nx.DiGraph()

        module_map = {m.module_name: m for m in modules}

        for module in modules:
            self._add_module_node(graph, module)

        for module in modules:
            self._add_import_edges(graph, module, module_map)
            self._add_class_nodes_and_edges(graph, module)
            self._add_function_nodes_and_edges(graph, module)

        if max_depth is not None:
            self._prune_by_depth(graph, max_depth)

        return graph

    def _add_module_node(self, graph: nx.DiGraph, module: ParsedModule) -> None:
        graph.add_node(
            module.module_name,
            label=module.module_name,
            type=NODE_TYPE_MODULE,
        )

    def _add_import_edges(
        self,
        graph: nx.DiGraph,
        module: ParsedModule,
        module_map: dict[str, ParsedModule],
    ) -> None:
        for imported in module.imports:
            if imported in module_map:
                graph.add_edge(
                    module.module_name,
                    imported,
                    kind="import",
                )

    def _add_class_nodes_and_edges(self, graph: nx.DiGraph, module: ParsedModule) -> None:
        for cls in module.classes.values():
            class_id = f"{module.module_name}.{cls.name}"
            graph.add_node(
                class_id,
                label=cls.name,
                type=NODE_TYPE_CLASS,
            )
            graph.add_edge(module.module_name, class_id, kind="contains")

            for base in cls.bases:
                base_id = base
                if base_id in graph:
                    graph.add_edge(class_id, base_id, kind="inherits")

    def _add_function_nodes_and_edges(
        self,
        graph: nx.DiGraph,
        module: ParsedModule,
    ) -> None:
        for func in module.functions.values():
            graph.add_node(
                func.qualified_name,
                label=func.name,
                type=NODE_TYPE_FUNCTION,
            )
            graph.add_edge(module.module_name, func.qualified_name, kind="contains")

            for called in func.calls:
                if called in graph:
                    graph.add_edge(func.qualified_name, called, kind="calls")

    def _prune_by_depth(self, graph: nx.DiGraph, max_depth: int) -> None:
        roots = [n for n, deg in graph.in_degree() if deg == 0]
        keep = set()

        for root in roots:
            lengths = nx.single_source_shortest_path_length(graph, root, cutoff=max_depth)
            keep.update(lengths.keys())

        to_remove = [n for n in graph.nodes if n not in keep]
        graph.remove_nodes_from(to_remove)

