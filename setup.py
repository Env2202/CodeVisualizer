from pathlib import Path

from setuptools import setup


def read_readme() -> str:
    readme_path = Path(__file__).parent / "README.md"
    if readme_path.exists():
        return readme_path.read_text(encoding="utf-8")
    return ""


setup(
    name="code-visualizer",
    version="0.1.0",
    description="Offline Python codebase analyzer that builds dependency graphs and HTML visualizations.",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    author="CodeVisualizer Contributors",
    license="MIT",
    packages=["code_visualizer"],
    package_dir={"": "src"},
    python_requires=">=3.9",
    install_requires=[
        "networkx>=3.0,<4.0",
        "graphviz>=0.20,<0.21",
        "jinja2>=3.0,<4.0",
    ],
    entry_points={
        "console_scripts": [
            "code-visualizer=code_visualizer.analyzer:main",
        ],
    },
)
