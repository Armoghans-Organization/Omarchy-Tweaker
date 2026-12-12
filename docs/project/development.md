---
description: Local setup, tooling, testing, docs workflow, and release workflow for Omarchy Tweaker.
icon: material/tools
subtitle: Local setup and tooling
mermaid: true
---

# Development

Developer guide for working on Omarchy Tweaker.

---

## Local Setup

```bash
git clone https://github.com/Armoghans-Organization/Omarchy-Tweaker.git
cd Omarchy-Tweaker
uv sync --all-groups
```

### Prerequisites

- Python 3.13+
- `uv`
- Omarchy Linux for realistic manual testing of system-integrated steps
- Optional tools depending on what you test: Docker, Caddy, rclone, ollama, `omarchy`

!!! warning "Do not test destructive steps on your real system blindly"
    Use mocks/tests for automated validation. For manual runs, use confirmations carefully and prefer isolated environments when possible.

---

## Common Commands

| Task | Command |
|---|---|
| Lint | `uv run poe lint` |
| Auto-fix lint | `uv run poe lint-fix` |
| Format | `uv run poe format` |
| Check formatting | `uv run poe format-check` |
| Type check | `uv run poe typecheck` |
| Tests | `uv run poe test` |
| Coverage | `uv run poe coverage` |
| Build package | `uv run poe build` |
| Docs serve | `uv run poe docs` |
| Docs build (strict) | `uv run poe docs-build` |
| Full CI-style checks | `uv run poe ci` |
| Combined local check | `uv run poe check` |

---

## Quality Pipeline

```mermaid
flowchart LR
    A[Code change] --> B[Ruff lint/format]
    B --> C[Mypy]
    C --> D[Pytest]
    D --> E[Docs build]
    E --> F[Package build]
```

## Project Conventions

- Python 3.13+
- Typer for CLI
- Rich for UI
- InquirerPy for interactive prompts
- Pydantic for validation/config models
- `uv` for dependency/build management
- `subprocess` with argument lists (no `shell=True`)

## Codebase Map (Where to Edit)

| Change | Start here |
|---|---|
| Add/change a CLI command | `src/omarchy_tweaker/commands/`, `src/omarchy_tweaker/cli.py` |
| Change default step order | `src/omarchy_tweaker/startup.py` |
| Change a feature implementation | `src/omarchy_tweaker/functions/` |
| Change UI behavior/theme rendering | `src/omarchy_tweaker/functions/ui.py` |
| Change dotfile assets | `src/omarchy_tweaker/dotfiles/` |
| Change container assets | `src/omarchy_tweaker/containers/` |
| Update docs nav | `zensical.toml` |

## Testing Guidance

- Mock system commands and filesystem side effects.
- Do not run destructive real commands in tests.
- Add tests for both success and failure paths.
- For command modules, test delegation and user-visible outcomes.

```bash
# focused test examples
uv run pytest tests/test_dotfiles.py -q
uv run pytest tests/test_containers.py -q
uv run pytest tests/test_cli.py -q
```

## Docs Workflow

```bash
# generate changelog/release notes pages and serve docs
uv run poe docs

# strict build (used in CI/docs workflows)
uv run poe docs-build
```

!!! note "Generated docs pages"
    `docs/changelog.md` and `docs/release-notes.md` (and project copies used in release/docs flows) are generated during docs/release workflows and may be cleaned by `uv run poe clean`.

### Docs source-of-truth rule

When documenting behavior, prefer these sources:

- `src/omarchy_tweaker/startup.py` for default flow
- `src/omarchy_tweaker/functions/*.py` for actual behavior
- `src/omarchy_tweaker/config/*`, `dotfiles/*`, `containers/*`, `hypr/*`, `script/*` for bundled assets
- `zensical.toml` for nav/structure

## Useful Environment Overrides

| Variable | Purpose |
|---|---|
| `OMARCHY_TWEAKER_LOG_DIR` | Override log directory |
| `OMARCHY_TWEAKER_DOTFILES_DIR` | Use an alternate dotfiles source directory |
| `OMARCHY_TWEAKER_CONTAINERS_DIR` | Use an alternate containers source directory |
| `OMARCHY_TWEAKER_SCRIPTS_DIR` | Use an alternate bundled scripts source directory |
| `OMARCHY_TWEAKER_HYPR_DIR` | Use an alternate Hypr source directory |
| `OMARCHY_TWEAKER_AI_DIR` | Use an alternate AI assets source directory |

## Release Basics

- Version source of truth: `pyproject.toml`
- Tag format: `vX.Y.Z`
- Release workflow validates tag/version match and publishes artifacts
- Docs are built/deployed via GitHub Pages workflow (`.github/workflows/docs.yml`)

```mermaid
flowchart TD
    A[Update code + docs] --> B[Run checks/tests]
    B --> C[Bump version in pyproject.toml]
    C --> D[Tag vX.Y.Z]
    D --> E[Release workflow builds/publishes]
    E --> F[Docs workflow builds/deploys Pages]
```
