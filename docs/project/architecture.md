---
description: Runtime flow, module responsibilities, configuration/assets layout, and extension points for Omarchy Tweaker.
icon: material/sitemap
subtitle: Runtime and modules
mermaid: true
---

# Architecture

How Omarchy Tweaker is structured and why.

---

## Design Goals

- **Simple CLI-first UX**
- **Safe system changes**
- **Modular, testable code**
- **No hidden behavior**

## High-Level Architecture

```mermaid
flowchart TD
    A[omarchy-tweaker / python -m omarchy_tweaker] --> B[bootstrap/main]
    B --> C[cli.py Typer app]
    C -->|no args| D[startup.run_default]
    C -->|subcommand| E[commands/*.py]
    D --> F[functions/*.py steps]
    E --> F
    F --> G[screens/* + functions/ui.py]
    F --> H[filesystem / subprocess / config loaders]
    H --> I[Omarchy / pacman / yay / docker / rclone / systemctl / limine-mkinitcpio]
```

## Module Responsibilities

| Layer | Path | Responsibility |
|---|---|---|
| Entry points | `src/omarchy_tweaker/__init__.py`, `__main__.py`, `src/omarchy_tweaker_bootstrap/` | Start app / delegate |
| CLI | `src/omarchy_tweaker/cli.py`, `commands/` | Parse commands, route to features |
| Startup flow | `src/omarchy_tweaker/startup.py` | Default ordered sequence and per-step confirmation |
| Business logic | `src/omarchy_tweaker/functions/` | Actual step implementations |
| UI | `src/omarchy_tweaker/functions/ui.py`, `screens/` | Theme, prompts, rendering, terminal UX, virtual terminal/progress |
| Bundled assets | `dotfiles/`, `containers/`, `script/`, `hypr/`, `config/` | Source-of-truth files applied by steps |
| Tests | `tests/` | Behavior and regression coverage |

## Startup Sequence (Code-Level)

`startup.py` defines the default 12-step order. The root Typer callback delegates to `run_default()` when no subcommand is passed.

```mermaid
sequenceDiagram
    participant U as User
    participant CLI as cli.py
    participant S as startup.py
    participant UI as ui/screens
    participant F as functions/*
    U->>CLI: omarchy-tweaker
    CLI->>S: run_default
    S->>UI: show_banner
    S->>UI: render setup plan table
    loop default sequence
        S->>U: confirm step
        alt confirmed
            S->>F: run_step
            F->>UI: section/prompt/progress
            F->>F: validate + execute + report
        else skipped
            S->>UI: warning/info
        end
    end
```

## UI Architecture

```mermaid
flowchart LR
    T[~/.config/omarchy/current/theme/colors.toml] --> U[ui.py theme loader]
    U --> R[Rich styles + console]
    U --> P[InquirerPy/Prompt Toolkit styles]
    R --> C[Panels/Tables/Trees/Progress/Virtual Terminal]
    P --> Q[Confirm/Select/Checkbox/Password prompts]
    C --> X[Consistent themed CLI]
    Q --> X
```

### UI responsibilities (practical)

- Load Omarchy theme colors (with fallbacks) for consistent styling.
- Standardize sections, messages, prompts, tables, trees, and command output rendering.
- Run long commands through a visible progress/virtual-terminal experience instead of silent subprocess calls.

## Safety Architecture

- Command execution uses argument lists (`subprocess` without `shell=True`).
- Meaningful actions are confirmation-gated.
- File replacement flows back up destinations before overwrite (where applicable).
- Symlink operations target destination paths and can renew wrong/broken links safely.
- Idempotent checks avoid unnecessary churn (already-linked files, already-installed items, etc.).

## Data/Asset Sources

| Asset type | Location | Used by |
|---|---|---|
| Dotfiles catalogs | `src/omarchy_tweaker/dotfiles/` | `dotfiles` step |
| Container definitions | `src/omarchy_tweaker/containers/` | `containers` step |
| Bundled scripts | `src/omarchy_tweaker/script/` | `scripts` step |
| Hyprland config | `src/omarchy_tweaker/hypr/` | `hypr` step |
| Plugin catalog/config | `src/omarchy_tweaker/config/plugins.ini`, `src/omarchy_tweaker/config/shell.json` | `plugins` step |
| AI assets | `src/omarchy_tweaker/AI/` | `ai` step |

## Runtime Files and Overrides

| Path / Env var | Purpose |
|---|---|
| `~/.config/omarchy/current/theme/colors.toml` | Theme colors for CLI styling |
| `$XDG_STATE_HOME/omarchy_tweaker/logs/` (or `~/.local/state/...`) | Session logs |
| `OMARCHY_TWEAKER_LOG_DIR` | Override log directory |
| `OMARCHY_TWEAKER_DOTFILES_DIR` | Override dotfiles source directory |
| `OMARCHY_TWEAKER_CONTAINERS_DIR` | Override containers source directory |
| `OMARCHY_TWEAKER_SCRIPTS_DIR` | Override bundled scripts source directory |
| `OMARCHY_TWEAKER_HYPR_DIR` | Override Hyprland source directory |
| `OMARCHY_TWEAKER_AI_DIR` | Override AI assets source directory |

## Extension Points (When Adding a New Step)

```mermaid
flowchart LR
    A[Add functions/<feature>.py] --> B[Add commands/<feature>.py]
    B --> C[Register in cli.py/commands]
    C --> D[Optionally add to startup.py sequence]
    D --> E[Add tests + docs page + nav entry]
```

### Practical checklist

- Keep implementation logic in `functions/` (not in the command wrapper).
- Reuse `ui.py` for prompts and output.
- Use argument-list subprocess calls and explicit error handling.
- Add tests with mocked system effects.
- Update docs (`docs/features/...`, `docs/commands.md`, and `zensical.toml` nav if needed).
