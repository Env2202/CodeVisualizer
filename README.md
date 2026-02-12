# CodeVisualizer

CodeVisualizer is an offline Python-based tool that analyzes codebases and generates
dependency graphs showing relationships between modules, classes, and functions.

It scans a target directory, builds a graph using NetworkX, and renders interactive
HTML visualizations (with D3.js), Graphviz DOT files, or JSON output for further
processing.

## Features

- Static analysis using Python's built-in `ast` module
- Module, class, and function nodes
- Import, inheritance, and call relationships
- Output formats:
  - Interactive HTML (D3.js)
  - Graphviz DOT
  - JSON

## Installation

Create and activate a virtual environment, then install the package (Linux/Ubuntu):

```bash
python -m venv .venv
source .venv/bin/activate

pip install -e .
```

This installs the `code-visualizer` CLI.

## Usage

Basic invocation (CLI mode requires path argument):

```bash
code-visualizer path/to/project
```

If no arguments are provided, a basic GUI will launch with fields for project path, output folder, output format dropdown (default: html), and buttons to start analysis or quit.

Options:

- `--output-format {html,dot,json}`: Output format (default: `html`)
- `--output-dir DIR`: Directory for output files (default: `./output`)
- `--depth N`: Maximum traversal depth (optional)
- `--language LANG`: Language filter (currently only `python` is supported)
- `--exclude PATTERN...`: Directory or file name patterns to exclude

Example:

```bash
code-visualizer examples/sample_project --output-format html --output-dir out
```

## Development

Run tests with:

```bash
pip install -r requirements.txt
pip install pytest
pytest
```

See `CONTRIBUTING.md` for coding standards and contribution guidelines.

