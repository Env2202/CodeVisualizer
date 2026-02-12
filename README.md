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

## GUI Mode and Display Setup

If no arguments are passed, the tool launches a basic GUI (cross-platform via tkinter). This requires an active graphical display server. See below for platform-specific setup.

### Linux/Ubuntu
1. Run in a graphical desktop session (e.g., GNOME/KDE, not pure SSH).
2. Check/set DISPLAY: `echo $DISPLAY` (usually `:0`). If unset: `export DISPLAY=:0` (or your X server value).
3. For SSH: Use X forwarding `ssh -X user@remote` (requires X server on client).
4. For Wayland (Ubuntu default): `echo $WAYLAND_DISPLAY` (e.g., `wayland-0`). Fallback to XWayland: `export DISPLAY=:1`.
5. Headless (servers/CI): Install Xvfb `sudo apt-get install -y xvfb` then run `xvfb-run code-visualizer` (or `xvfb-run --auto-servernum code-visualizer`).
6. Test: `xclock` or `echo $DISPLAY`.

#### Docker Container (common case)
Docker runs headless/isolated by default (even if host vars are passed). 
1. Mount X11 socket and env: `docker run -v /tmp/.X11-unix:/tmp/.X11-unix -e DISPLAY=$DISPLAY --rm your-image`
2. For security/permissions: Add `--user $(id -u):$(id -g)` or `xhost +local:docker` on host.
3. Inside container: Install Xvfb (`apt-get update && apt-get install -y xvfb`) then `xvfb-run code-visualizer`.
4. Alternative: Use `--privileged -e DISPLAY` or dedicated tools like `x11docker`.
5. Verify inside container: `apt-get install -y x11-apps && xclock`.

### Windows
- GUI should launch automatically in desktop sessions.
- If issues (rare): Ensure no headless mode; run from File Explorer or `start cmd`.
- WSL users: Enable WSLg (`wsl --update`) or use Windows X server like VcXsrv, set `export DISPLAY=$(ip route | grep default | awk '{print $3}'):0`.

### macOS
- GUI launches in graphical sessions (no extra setup usually needed).
- If issues: Ensure not in SSH/Terminal without Aqua; restart Finder or check System Settings > Displays.
- Headless: Use XQuartz (install via brew) and `export DISPLAY=:0`.

For persistent issues, run with a path argument to use CLI mode: `code-visualizer /path/to/project`.

## Development

Run tests with:

```bash
pip install -r requirements.txt
pip install pytest
pytest
```

See `CONTRIBUTING.md` for coding standards and contribution guidelines.

