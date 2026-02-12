"""
Main analysis orchestrator for CodeVisualizer.

This module coordinates scanning a codebase, parsing source files,
building dependency graphs, and generating visualizations or serialized
representations.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Optional, Sequence, Set

from .parser import ParsedModule, PythonParser
from .graph_builder import DependencyGraphBuilder
from .visualizer import GraphVisualizer


SUPPORTED_LANGUAGES = {"python"}


@dataclass
class AnalysisOptions:
    root: Path
    output_format: str = "html"
    output_dir: Path = Path("output")
    depth: Optional[int] = None
    language: str = "python"
    exclude: Sequence[str] = ()


def discover_python_files(root: Path, exclude: Sequence[str]) -> List[Path]:
    """Recursively discover Python source files under ``root``."""
    patterns: Set[str] = set(exclude)
    files: List[Path] = []

    for path in root.rglob("*.py"):
        relative = path.relative_to(root)
        if any(part in patterns for part in relative.parts):
            continue
        files.append(path)
    return files


def analyze(options: AnalysisOptions) -> Path:
    """
    Perform a full analysis run and return the path to the main output file.
    """
    if options.language not in SUPPORTED_LANGUAGES:
        raise ValueError(f"Unsupported language: {options.language}")

    options.output_dir.mkdir(parents=True, exist_ok=True)

    parser = PythonParser()
    modules: List[ParsedModule] = []

    source_files = discover_python_files(options.root, options.exclude)
    for path in source_files:
        modules.append(parser.parse_file(path))

    builder = DependencyGraphBuilder()
    graph = builder.build(modules, max_depth=options.depth)

    visualizer = GraphVisualizer()

    if options.output_format == "html":
        output_path = options.output_dir / "dependency_graph.html"
        visualizer.to_html(graph, output_path)
    elif options.output_format == "dot":
        output_path = options.output_dir / "dependency_graph.dot"
        visualizer.to_dot(graph, output_path)
    elif options.output_format == "json":
        output_path = options.output_dir / "dependency_graph.json"
        visualizer.to_json(graph, output_path)
    else:
        raise ValueError(f"Unsupported output format: {options.output_format}")

    return output_path


def _parse_args(argv: Optional[Sequence[str]] = None) -> AnalysisOptions:
    parser = argparse.ArgumentParser(
        prog="code-visualizer",
        description="Analyze a Python codebase and generate dependency graphs.",
    )

    parser.add_argument(
        "path",
        type=str,
        help="Path to the root of the codebase to analyze.",
    )
    parser.add_argument(
        "--output-format",
        choices=["html", "dot", "json"],
        default="html",
        help="Output format (default: html).",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="output",
        help="Directory where output files will be written.",
    )
    parser.add_argument(
        "--depth",
        type=int,
        default=None,
        help="Maximum depth for graph traversal (optional).",
    )
    parser.add_argument(
        "--language",
        type=str,
        default="python",
        help="Language to analyze (currently only 'python' is supported).",
    )
    parser.add_argument(
        "--exclude",
        nargs="*",
        default=[],
        help="One or more directory or file name patterns to exclude.",
    )

    args = parser.parse_args(argv)

    return AnalysisOptions(
        root=Path(args.path).resolve(),
        output_format=args.output_format,
        output_dir=Path(args.output_dir).resolve(),
        depth=args.depth,
        language=args.language,
        exclude=args.exclude,
    )


def main(argv: Optional[Sequence[str]] = None) -> None:
    """Entry point for the ``code-visualizer`` CLI."""
    options = _parse_args(argv)
    output_path = analyze(options)
    print(f"Analysis complete. Output written to: {output_path}")


if __name__ == "__main__":
    main()

