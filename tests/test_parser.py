from pathlib import Path

from code_visualizer.parser import PythonParser


def test_python_parser_parses_simple_module(tmp_path: Path) -> None:
    source = "import sys\n\n\ndef foo():\n    return sys.version\n"
    path = tmp_path / "mod.py"
    path.write_text(source, encoding="utf-8")

    parser = PythonParser()
    parsed = parser.parse_file(path)

    assert "sys" in parsed.imports
    assert any("foo" in name for name in parsed.functions.keys())

