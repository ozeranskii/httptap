---
description: How to set up a development environment and contribute code, tests, and docs to httptap.
---

# Contributing

We welcome contributions to httptap! This guide will help you get started.

## Code of Conduct

Please note that this project follows
the [Contributor Covenant Code of Conduct](https://github.com/ozeranskii/httptap/blob/main/CODE_OF_CONDUCT.md). By
participating, you are expected to uphold this code.

## Getting Started

### Prerequisites

- Python 3.11 or higher (CPython)
- [uv](https://github.com/astral-sh/uv) package manager
- Git

### Setting Up Development Environment

1. **Fork and clone the repository:**

   ```bash
   git clone https://github.com/YOUR_USERNAME/httptap.git
   cd httptap
   ```

2. **Install dependencies:**

   ```bash
   uv sync
   ```

3. **Verify installation:**

   ```bash
   uv run httptap --version
   ```

## Development Workflow

### Running Tests

Run the full test suite:

```bash
uv run pytest
```

Run with coverage:

```bash
uv run pytest --cov --cov-report=html
```

View coverage report:

```bash
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
```

### Code Quality

#### Linting

Run Ruff linter:

```bash
uv run ruff check
```

Auto-fix issues:

```bash
uv run ruff check --fix
```

#### Formatting

Check formatting:

```bash
uv run ruff format --check
```

Auto-format code:

```bash
uv run ruff format .
```

#### Type Checking

Run mypy:

```bash
uv run mypy httptap
```

### Running Benchmarks

Performance benchmarks use [pytest-codspeed](https://codspeed.io) and run automatically in CI:

```bash
# Run benchmarks locally (validates correctness, no performance data)
uv run pytest tests/test_benchmarks.py --codspeed

# Measure wall-clock time locally, with a results table
uv run pytest tests/test_benchmarks.py --codspeed --codspeed-mode=walltime

# Run benchmarks without CodSpeed (as regular tests)
uv run pytest tests/test_benchmarks.py
```

Benchmarks cover pure-computation functions across models, formatters, utils, and exporter modules. CI measures CPU instructions (`simulation`) and memory allocations (`memory`).

Use `--codspeed-mode=walltime` to check an optimization locally without waiting for CI; it takes roughly two seconds per benchmark. Wall-clock numbers are inherently noisy on shared hardware, so CI relies on `simulation` instead — treat local walltime results as a directional signal, not as the value CI will report.

### Running the End-to-End Tests

The suite in `tests/e2e` runs the `httptap` CLI as a subprocess against local HTTP, TLS, proxy, SOCKS5 and OTLP servers. A plain `uv run pytest` does not collect it; pass the directory explicitly:

```bash
# Against the source checkout (the otel extra is needed for the OTLP tests)
uv run --extra otel pytest tests/e2e --no-cov -n auto

# Against another build, such as an installed wheel
uv run pytest tests/e2e --no-cov -n auto --httptap /path/to/venv/bin/httptap
```

CI runs it against the built wheel and the container image, and the daily **E2E matrix** workflow repeats it on Linux, macOS and Windows with Python 3.11, 3.13, 3.14, 3.14t, 3.15, 3.15t, 3.16 and 3.16t. See [tests/e2e/README.md](https://github.com/ozeranskii/httptap/blob/main/tests/e2e/README.md) for running it against a Docker image and for all options.

### Running Locally

Test your changes:

```bash
uv run httptap https://httpbin.io
```

Or install in editable mode:

```bash
uv pip install -e .
httptap https://httpbin.io
```

## Making Changes

### Branch Naming

Use descriptive branch names:

- `feature/add-http2-support` - New features
- `fix/tls-timeout-issue` - Bug fixes
- `docs/update-api-reference` - Documentation
- `refactor/extract-parser` - Code refactoring

### Commit Messages

Follow conventional commits format:

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**

- `feat` - New feature
- `fix` - Bug fix
- `docs` - Documentation changes
- `refactor` - Code refactoring
- `test` - Adding/updating tests
- `chore` - Maintenance tasks
- `perf` - Performance improvements

**Examples:**

```
feat(cli): add --timeout flag for request timeout

Add command-line option to specify custom timeout for HTTP requests.
Defaults to 20 seconds if not specified.

Closes #123
```

```
fix(tls): handle certificate expiry edge case

Fix crash when certificate expiry date is in the past.
Now properly reports negative days and warns user.

Fixes #456
```

### Code Style

Follow the [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html):

- Use type hints for all function signatures
- Write docstrings for all public APIs
- Keep lines under 120 characters
- Use double quotes for strings
- Follow PEP 8 naming conventions

**Example:**

```python
def resolve_hostname(host: str, timeout: float = 5.0) -> tuple[str, str]:
    """Resolve hostname to IP address.

    Args:
        host: Hostname to resolve.
        timeout: Maximum time to wait in seconds.

    Returns:
        Tuple of (ip_address, family).

    Raises:
        DNSError: If resolution fails.
    """
    pass
```

### Testing Guidelines

- Write tests for all new features
- Maintain or improve code coverage
- Use descriptive test names
- Mock external dependencies (DNS, TLS, HTTP)
- Test both success and failure cases

**Example:**

```python
def test_analyzer_follows_redirects(mock_http_client):
    """Test that analyzer follows redirect chains correctly."""
    analyzer = HTTPTapAnalyzer(follow_redirects=True)
    steps = analyzer.analyze_url("https://httpbin.io/redirect/3")

    assert len(steps) == 4  # Initial + 3 redirects
    assert steps[-1].response.status == 200
```

## Pull Request Process

1. **Create a feature branch:**

   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes and commit:**

   ```bash
   git add .
   git commit -m "feat: add awesome feature"
   ```

3. **Push to your fork:**

   ```bash
   git push origin feature/your-feature-name
   ```

4. **Create a Pull Request:**

    - Go to the [httptap repository](https://github.com/ozeranskii/httptap)
    - Click "New Pull Request"
    - Select your branch
    - Fill out the PR template

### PR Checklist

Before submitting, ensure:

- [ ] Tests pass (`uv run pytest`)
- [ ] Code is formatted (`uv run ruff format .`)
- [ ] Linter passes (`uv run ruff check`)
- [ ] Type checks pass (`uv run mypy httptap`)
- [ ] Documentation is updated (if needed)
- [ ] Commit messages follow conventional format (`CHANGELOG.md` is generated from them by git-cliff at release time; do not edit it by hand)

## Documentation

### Updating Docs

Documentation is in the `docs/` directory:

```
docs/
├── getting-started/
├── usage/
├── api/
├── development/
└── about/
```

Build docs locally:

```bash
uv sync --group docs
uv run mkdocs serve
```

View at: http://127.0.0.1:8000

CI builds the site with `uv run mkdocs build --strict`. The social cards need the Cairo library. On Apple Silicon
Macs, Homebrew installs it to `/opt/homebrew/lib`, which is not on the dynamic loader's default search path, and
`uv run` drops `DYLD_*` variables, so run MkDocs from the virtual environment directly:

```bash
brew install cairo
DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib .venv/bin/mkdocs build --strict
```

### Documentation Standards

- Use clear, concise language
- Include code examples
- Keep examples realistic and practical
- Use proper Markdown formatting
- Test all code examples

## Areas for Contribution

### Good First Issues

Look for issues labeled [`good first issue`](https://github.com/ozeranskii/httptap/labels/good%20first%20issue) - these
are beginner-friendly.

### Help Wanted

Issues labeled [`help wanted`](https://github.com/ozeranskii/httptap/labels/help%20wanted) are priorities we'd love
assistance with.

### Ideas for Contributions

These follow the in-scope themes of the
[roadmap](https://github.com/ozeranskii/httptap/blob/main/ROADMAP.md), which also lists the non-goals
(load testing, non-HTTP protocols such as WebSocket or gRPC, a GUI/TUI, a plugin loader):

- **Timing accuracy** - Refinements to trace hooks and the fallback estimates
- **More export formats** - Further machine-readable exporters driven by a concrete need (Prometheus and
  OpenTelemetry export already ship)
- **SLO extensions** - Relative budgets against a baseline, soft vs hard SLOs
- **More TLS details** - OCSP, certificate chain analysis
- **HTTP/3 support** - Once stable Python support lands upstream
- **Documentation** - Worked examples, troubleshooting recipes, integration cookbooks

## Getting Help

- **GitHub Issues** - Bug reports and feature requests
- **Discussions** - Questions and general discussion
- **Discord** - Real-time chat (coming soon)

## Recognition

Contributors are recognized in:

- [CHANGELOG.md](https://github.com/ozeranskii/httptap/blob/main/CHANGELOG.md)
- GitHub Contributors page
- Release notes

Thank you for contributing to httptap! 🎉
