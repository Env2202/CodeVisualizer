"""
Main analysis orchestrator for CodeVisualizer.

This module coordinates scanning a codebase, parsing source files,
building dependency graphs, and generating visualizations or serialized
representations.
"""

from __future__ import annotations

import argparse
import sys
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


def launch_gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk

    def browse_project():
        path = filedialog.askdirectory(title="Select Project Directory")
        if path:
            project_entry.delete(0, tk.END)
            project_entry.insert(0, path)

    def browse_output():
        path = filedialog.askdirectory(title="Select Output Directory")
        if path:
            output_entry.delete(0, tk.END)
            output_entry.insert(0, path)

    def start_analysis():
        project_path = project_entry.get().strip()
        output_dir_str = output_entry.get().strip()
        output_format = format_var.get()
        if not project_path or not output_dir_str:
            messagebox.showerror("Error", "Please select project path and output directory.")
            return
        try:
            options = AnalysisOptions(
                root=Path(project_path).resolve(),
                output_format=output_format,
                output_dir=Path(output_dir_str).resolve(),
            )
            output_path = analyze(options)
            messagebox.showinfo("Success", f"Analysis complete. Output written to: {output_path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    try:
        root_win = tk.Tk()
        root_win.title("CodeVisualizer")
        root_win.geometry("600x200")

        tk.Label(root_win, text="Project Path:").grid(row=0, column=0, padx=10, pady=10, sticky="e")
        project_entry = tk.Entry(root_win, width=50)
        project_entry.grid(row=0, column=1, padx=10, pady=10)
        tk.Button(root_win, text="Browse", command=browse_project).grid(row=0, column=2, padx=10, pady=10)

        tk.Label(root_win, text="Output Folder:").grid(row=1, column=0, padx=10, pady=10, sticky="e")
        output_entry = tk.Entry(root_win, width=50)
        output_entry.grid(row=1, column=1, padx=10, pady=10)
        tk.Button(root_win, text="Browse", command=browse_output).grid(row=1, column=2, padx=10, pady=10)

        tk.Label(root_win, text="Output Format:").grid(row=2, column=0, padx=10, pady=10, sticky="e")
        format_var = tk.StringVar(value="html")
        format_combo = ttk.Combobox(root_win, textvariable=format_var, values=["html", "dot", "json"], state="readonly", width=47)
        format_combo.grid(row=2, column=1, padx=10, pady=10, sticky="w")

        tk.Button(root_win, text="Start Analysis", command=start_analysis, width=20).grid(row=3, column=1, pady=20)
        tk.Button(root_win, text="Quit", command=root_win.quit, width=10).grid(row=3, column=2, pady=20)

        root_win.mainloop()
    except tk.TclError as e:
        err_str = str(e).lower()
        if "no display name" in err_str or "display" in err_str or "cannot connect" in err_str:
            print("Error: No graphical display available (headless environment).")
            print("The GUI requires a display server and works on Windows, macOS, and Linux (with X11/Wayland).")
            print("Please run with a project path argument for CLI mode, e.g.:")
            print("  code-visualizer /path/to/project")
            print("See README.md#gui-mode-and-display-setup for detailed platform instructions.")
            if sys.platform.startswith("linux"):
                print("Or ensure $DISPLAY (or $WAYLAND_DISPLAY) is set and a desktop session is active.")
                print("If in Docker: See README.md#docker-container for mounts/Xvfb setup.")
            elif sys.platform == "darwin":
                print("Or ensure you are running in a graphical macOS session.")
            else:
                print("Or ensure you are running in a graphical desktop session.")
            return
        raise


def _parse_args(argv: Optional[Sequence[str]] = None) -> AnalysisOptions:
    parser = argparse.ArgumentParser(
        prog="code-visualizer",
        description="Analyze a Python codebase and generate dependency graphs.",
    )

    parser.add_argument(
        "path",
        type=str,
        nargs="?",
        default=None,
        help="Path to the root of the codebase to analyze. If omitted, launches GUI.",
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

    if args.path is None:
        parser.error("the following arguments are required: path")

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
    if argv is None:
        argv = sys.argv[1:]
    if not argv:
        launch_gui()
        return
    options = _parse_args(argv)
    output_path = analyze(options)
    print(f"Analysis complete. Output written to: {output_path}")


if __name__ == "__main__":
    main()

