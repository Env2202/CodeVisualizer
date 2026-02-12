from pathlib import Path

from code_visualizer.analyzer import AnalysisOptions, analyze


def test_analyze_runs_on_sample_project(tmp_path: Path) -> None:
    # Smoke test to ensure the pipeline runs end-to-end.
    project_root = Path(__file__).parents[1] / "examples" / "sample_project"
    output_dir = tmp_path / "out"

    options = AnalysisOptions(
        root=project_root,
        output_format="json",
        output_dir=output_dir,
        depth=None,
        language="python",
        exclude=[],
    )

    output_path = analyze(options)
    assert output_path.exists()

