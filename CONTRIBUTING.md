# Contributing to CodeVisualizer

Thank you for your interest in contributing!

## Code Style

- Follow **PEP 8** for Python style.
- Use **type hints** (PEP 484) for all public functions.
- Keep lines under **100 characters**.
- Use `pathlib.Path` for filesystem paths.

## Development Workflow

1. Create a virtual environment and install dependencies:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate  # On Windows

   pip install -r requirements.txt
   pip install -e .[dev]
   ```

2. Run tests:

   ```bash
   pytest
   ```

3. Format and lint (if configured):

   - Black, isort, flake8, or similar tools may be used as the project evolves.

## Testing

- Write **unit tests** for new features and bug fixes.
- Place tests in the `tests/` directory.
- Prefer small, focused tests that are easy to understand.

## Pull Requests

- Keep PRs small and focused.
- Describe the problem and solution clearly.
- Include any relevant screenshots or sample outputs if behavior changes.

