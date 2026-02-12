"""
Python AST parser for CodeVisualizer.

Uses the built-in :mod:`ast` module to extract a simplified view of
modules, classes, functions, imports, and call relationships.
"""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Set


@dataclass
class ParsedModule:
    """Lightweight representation of a Python module."""

    path: Path
    module_name: str
    imports: Set[str] = field(default_factory=set)
    classes: Dict[str, "ParsedClass"] = field(default_factory=dict)
    functions: Dict[str, "ParsedFunction"] = field(default_factory=dict)
    calls: Set[str] = field(default_factory=set)


@dataclass
class ParsedClass:
    name: str
    bases: List[str] = field(default_factory=list)
    methods: Dict[str, "ParsedFunction"] = field(default_factory=dict)


@dataclass
class ParsedFunction:
    name: str
    qualified_name: str
    calls: Set[str] = field(default_factory=set)


class _CallCollector(ast.NodeVisitor):
    """Collects fully qualified call names within a function body."""

    def __init__(self) -> None:
        self.calls: Set[str] = set()

    def visit_Call(self, node: ast.Call) -> None:
        target = self._format_call(node.func)
        if target:
            self.calls.add(target)
        self.generic_visit(node)

    def _format_call(self, node: ast.AST) -> Optional[str]:
        if isinstance(node, ast.Name):
            return node.id
        if isinstance(node, ast.Attribute):
            parts: List[str] = []
            current: Optional[ast.AST] = node
            while isinstance(current, ast.Attribute):
                parts.append(current.attr)
                current = current.value
            if isinstance(current, ast.Name):
                parts.append(current.id)
            return ".".join(reversed(parts))
        return None


class PythonParser:
    """Parser that builds :class:`ParsedModule` instances from Python files."""

    def parse_file(self, path: Path) -> ParsedModule:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))

        module_name = self._module_name_from_path(path)
        parsed = ParsedModule(path=path, module_name=module_name)

        for node in tree.body:
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                self._handle_import(node, parsed)
            elif isinstance(node, ast.ClassDef):
                self._handle_class(node, parsed)
            elif isinstance(node, ast.FunctionDef):
                self._handle_function(node, parsed, enclosing_class=None)

        return parsed

    def _module_name_from_path(self, path: Path) -> str:
        parts = list(path.with_suffix("").parts)
        try:
            # Trim everything up to and including "src"
            src_index = parts.index("src")
            parts = parts[src_index + 1 :]
        except ValueError:
            pass
        return ".".join(parts)

    def _handle_import(self, node: ast.AST, module: ParsedModule) -> None:
        if isinstance(node, ast.Import):
            for alias in node.names:
                module.imports.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                module.imports.add(node.module)

    def _handle_class(self, node: ast.ClassDef, module: ParsedModule) -> None:
        bases: List[str] = []
        for base in node.bases:
            if isinstance(base, ast.Name):
                bases.append(base.id)
            elif isinstance(base, ast.Attribute):
                bases.append(ast.unparse(base))  # type: ignore[attr-defined]

        parsed_class = ParsedClass(name=node.name, bases=bases)

        for item in node.body:
            if isinstance(item, ast.FunctionDef):
                self._handle_function(item, module, enclosing_class=parsed_class)

        module.classes[node.name] = parsed_class

    def _handle_function(
        self,
        node: ast.FunctionDef,
        module: ParsedModule,
        enclosing_class: Optional[ParsedClass],
    ) -> None:
        if enclosing_class is None:
            qualified = f"{module.module_name}.{node.name}"
        else:
            qualified = f"{module.module_name}.{enclosing_class.name}.{node.name}"

        collector = _CallCollector()
        collector.visit(node)

        parsed_function = ParsedFunction(
            name=node.name,
            qualified_name=qualified,
            calls=collector.calls,
        )

        module.functions[qualified] = parsed_function
        module.calls.update(collector.calls)

        if enclosing_class is not None:
            enclosing_class.methods[node.name] = parsed_function

