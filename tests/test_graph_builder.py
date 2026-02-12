from code_visualizer.graph_builder import DependencyGraphBuilder
from code_visualizer.parser import ParsedModule


def test_graph_builder_creates_nodes_and_edges() -> None:
    module = ParsedModule(
        path=None,  # type: ignore[arg-type]
        module_name="sample",
    )
    module.imports.add("other")

    other = ParsedModule(
        path=None,  # type: ignore[arg-type]
        module_name="other",
    )

    builder = DependencyGraphBuilder()
    graph = builder.build([module, other])

    assert "sample" in graph.nodes
    assert "other" in graph.nodes
    assert ("sample", "other") in graph.edges

