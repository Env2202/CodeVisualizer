# CodeVisualizer Architecture

This document provides a high-level overview of the CodeVisualizer system.

## Components

- **Parser (`parser.py`)**: Uses Python's `ast` module to extract modules, classes,
  functions, imports, and call relationships.
- **Graph Builder (`graph_builder.py`)**: Consumes parsed modules and constructs a
  `networkx.DiGraph` representing dependencies.
- **Visualizer (`visualizer.py`)**: Renders graphs to HTML (with D3.js), Graphviz DOT,
  and JSON formats.
- **Analyzer (`analyzer.py`)**: Orchestrates scanning the filesystem, parsing files,
  building the graph, and invoking the visualizer.

## Data Flow

1. The analyzer discovers Python files under the target root.
2. The parser converts each file into a `ParsedModule` with information about imports,
   classes, functions, and calls.
3. The graph builder builds a directed graph:
   - Module nodes connect to imported module nodes via `import` edges.
   - Modules contain class and function nodes via `contains` edges.
   - Class nodes connect to base classes via `inherits` edges.
   - Function nodes connect to other functions they call via `calls` edges.
4. The visualizer renders the resulting graph into the requested output format.

## Extension Points

- Additional languages can be supported by introducing new parser implementations that
  produce `ParsedModule` instances.
- New visual output formats can be added by extending the `GraphVisualizer` with
  additional serializers.

