---
description: Personal Omarchy customization, automation, maintenance, and bootstrap toolkit documentation.
icon: material/home-variant
subtitle: Project overview
mermaid: true
---

<div align="center" markdown="1">

<h1 class='ot-h1'> Omarchy Tweaker </h1>

<img src="images/Banner.png" alt="Omarchy Tweaker Banner" class='ot-img' width="100%">

### Customize. Automate. Make Omarchy yours.

**A personal Omarchy customization, automation, and bootstrap toolkit.**

[Get started](getting-started.md){ .md-button .md-button--primary }
[Browse commands](commands.md){ .md-button }
[View on GitHub](https://github.com/Armoghans-Organization/Omarchy-Tweaker){ .md-button }

</div>
---

<div align="center" markdown="1">

[![License](https://img.shields.io/github/license/Armoghans-Organization/Omarchy-Tweaker?style=for-the-badge&label=LICENSE&color=e3b341)](https://github.com/Armoghans-Organization/Omarchy-Tweaker/blob/main/LICENSE)
[![Stars](https://img.shields.io/github/stars/Armoghans-Organization/Omarchy-Tweaker?style=for-the-badge&label=STARS&color=yellow)](https://github.com/Armoghans-Organization/Omarchy-Tweaker/stargazers)
[![Issues](https://img.shields.io/github/issues/Armoghans-Organization/Omarchy-Tweaker?style=for-the-badge&label=ISSUES&color=ff6b6b)](https://github.com/Armoghans-Organization/Omarchy-Tweaker/issues)

[![Omarchy](https://img.shields.io/badge/POWERED_BY-OMARCHY-7C83FD?style=for-the-badge&logo=linux&logoColor=white)](https://omarchy.org/)
[![Arch Linux](https://img.shields.io/badge/BASED_ON-ARCH_LINUX-1793D1?style=for-the-badge&logo=archlinux&logoColor=white)](https://archlinux.org/)
[![Python](https://img.shields.io/badge/PYTHON-3.13+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)

[![Last Commit](https://img.shields.io/github/last-commit/Armoghans-Organization/Omarchy-Tweaker?style=for-the-badge&label=LAST_COMMIT&color=orange)](https://github.com/Armoghans-Organization/Omarchy-Tweaker/commits)
[![Repository Size](https://img.shields.io/github/repo-size/Armoghans-Organization/Omarchy-Tweaker?style=for-the-badge&label=REPOSITORY_SIZE&color=informational)](https://github.com/Armoghans-Organization/Omarchy-Tweaker)

</div>

---

!!! info "A personal project, built around a real setup"
    Omarchy Tweaker is an evolving toolkit for customizing, automating, and maintaining a personal Omarchy installation. It is intentionally opinionated and terminal-first.

    It is not a universal Linux customization tool, a replacement for Omarchy, or a one-size-fits-all installer.

## What is Omarchy Tweaker?

**Omarchy Tweaker** is a Python-based terminal application that brings a personal Omarchy workflow into one guided, modular tool.

Instead of manually running many commands, copying configs by hand, and forgetting setup steps on a fresh machine, you can run one interactive CLI that walks through the process with confirmations, themed output, logs, and safe defaults.

!!! tip "Built for real personal setups"
    This project is designed specifically for **Omarchy Linux** (Arch-based). It is intentionally opinionated and optimized for a personal Omarchy workflow.

---

## At a Glance

| Area | What you get |
|---|---|
| **Guided setup** | A 12-step default flow in a sensible order (snapshot first, hardware workaround last) |
| **Safety first** | Confirm-before-change prompts, backups for replaced files, destination-safe symlinks, no shell-string command execution |
| **Dotfiles management** | 11 bundled catalogs, symlinks, rendered templates, and SSH/GPG key preparation |
| **System bootstrap** | Packages, directories, cleanup, plugins, scripts, Hyprland config |
| **Services & integrations** | Docker Compose containers, Caddy local reverse-proxy routes, rclone remotes/mounts, AI config linking |
| **Beautiful terminal UX** | Rich panels/tables/trees/progress + InquirerPy prompts, themed from your current Omarchy colors |
| **Developer-friendly** | Typed Python code, tests, Ruff/Mypy, Zensical docs, uv + Poe workflows |

---

## The Default Guided Flow

When you run `omarchy-tweaker` with no arguments, it shows a plan and then runs the guided sequence. You can skip any step.

```mermaid
flowchart TD
    A[Start omarchy-tweaker] --> B[1. Show Banner]
    B --> C[2. Snapshot]
    C --> D[3. Directories]
    D --> E[4. Cleanup]
    E --> F[5. Plugins]
    F --> G[6. Scripts]
    G --> H[7. Hyprland]
    H --> I[8. Packages]
    I --> J[9. Dotfiles]
    J --> K[10. Rclone]
    K --> L[11. Containers]
    L --> M[12. AI Tools]
    M --> N[13. Shutdown Patch]
    N --> O[Done]

    style C fill:#fef3c7,stroke:#d97706
    style E fill:#fee2e2,stroke:#dc2626
    style N fill:#fee2e2,stroke:#dc2626
    style O fill:#dcfce7,stroke:#16a34a
```

> **Why this order?** It starts with a restore point, prepares folders, cleans old items, applies core desktop/config pieces, installs packages, then handles cloud/containers/AI, and ends with an optional hardware-specific shutdown workaround.

---

## What the Project Covers

```mermaid
mindmap
  root[Omarchy Tweaker]
    Bootstrap
      Snapshot
      Directories
      Cleanup
      Packages
    Desktop
      Hyprland configs
      Omarchy plugins
      Bundled scripts
    Dotfiles
      Bat Foot Git
      Lazygit Tig Tmux
      Starship Superfile
      VSCode Zellij Zsh
      SSH/GPG prep
    Services
      Docker containers
      Caddy routes
      Rclone mounts
    Extras
      AI tool configs
      Ollama model pulls
      Shutdown workaround
      Misc browser assets
```

---

## Feature Coverage (Project Snapshot)

```mermaid
pie showData
    title Bundled Customization Areas
    "Dotfile Catalogs" : 11
    "Container Apps" : 5
    "Bundled Scripts" : 5
    "Hyprland Lua Files" : 4
    "Top-level CLI Steps" : 12
```

```mermaid
xychart-beta
    title "Bundled Assets by Type"
    x-axis ["Dotfiles", "Containers", "Scripts", "Hypr files", "CLI steps"]
    y-axis "Count" 0 --> 14
    bar [11, 5, 5, 4, 12]
```

---

## Containers, Caddy, and Local Custom Domains

The `containers` step can prepare selected Docker Compose apps and configure local Caddy routes (`*.localhost`).

| Container | Local domain | Upstream |
|---|---|---|
| Open WebUI | `http://openwebui.localhost` | `127.0.0.1:8080` |
| Atuin AI Server | `http://atuin.localhost` | `127.0.0.1:8888` |
| Dockhand | `http://dockhand.localhost` | `127.0.0.1:3003` |
| OmniRoute | `http://omniroute.localhost` | `127.0.0.1:20128` |
| SnapOtter | `http://snapotter.localhost` | `127.0.0.1:8010` |

The host-level Caddy config also includes local routes such as `omarchy.localhost`, `hugo.localhost`, `ollama.localhost`, `obsidian.localhost`, and `pihole.localhost`. See the [Containers guide](features/containers.md) for full Caddy behavior, managed imports, and per-container details.

---

## Quick Start

### 1. Install / run with uv

```bash
# From the repository
uv sync
uv run omarchy-tweaker
```

### 2. Run the full guided setup

```bash
uv run omarchy-tweaker
```

### 3. Or run one specific command

```bash
uv run omarchy-tweaker dotfiles
uv run omarchy-tweaker packages
uv run omarchy-tweaker containers
```

!!! note "No destructive shortcuts"
    The CLI is interactive by design. Steps that can change your system ask for confirmation before taking action.

---

## Example: What a Safe Step Looks Like

```text
┌──────────────────────────────────────────────────────────────┐
│ 󰒓 SYSTEM SNAPSHOT                                           │
│ 󰎚 Step 1/12                                                 │
│ 󰋼 Create an Omarchy restore point before making changes.     │
└──────────────────────────────────────────────────────────────┘

? Create a system snapshot now? (Recommended before making changes) (Y/n)
```

What happens next (only if you confirm):

- The app runs `omarchy snapshot create` through a visible terminal panel.
- Progress/output is shown in the UI.
- If the command is unavailable or fails, you get a clear error and the next step can still be handled safely.

---

## Safety Model

```mermaid
flowchart LR
    U[User chooses action] --> C{Confirmed?}
    C -- No --> S[Skip safely]
    C -- Yes --> V[Validate inputs/paths]
    V --> B[Backup when replacing files]
    B --> E[Execute command / write change]
    E --> R{Success?}
    R -- Yes --> OK[Report success]
    R -- No --> RB[Restore/report error]
```

| Safety control | How it helps |
|---|---|
| **Confirmation prompts** | You stay in control of every meaningful change |
| **Backups** | Existing files can be backed up before replacement |
| **Symlink checks** | Correct links are left alone; wrong links can be renewed safely |
| **No `shell=True`** | Commands are executed with argument lists (safer than shell strings) |
| **Idempotent behavior** | Re-running steps is designed to be practical and predictable |
| **Visible command output** | Long-running commands run in the UI with progress/terminal output |
| **Session logs** | Actions and command results are written to local log files for troubleshooting |

---

## UI/UX Highlights

Omarchy Tweaker’s CLI is built with **Rich + Typer + InquirerPy** and is styled to match your current Omarchy theme.

- **Theme-aware colors**: reads `~/.config/omarchy/current/theme/colors.toml` (with safe fallbacks).
- **Readable layout**: sections, subtitles, spacing, panels, tables, trees.
- **Nerd Font icons**: quick visual scanning for actions/status.
- **Live command feedback**: progress bars and virtual terminal output for command execution.
- **Predictable prompts**: consistent confirm/select/password flows.

---

## Documentation Map

| Section | Best for |
|---|---|
| **Getting Started** | Installation, prerequisites, first run, examples |
| **Reference** | Command list and CLI behavior |
| **Features** | Detailed guides for each step/module |
| **Dotfiles Catalog** | App-by-app dotfile details (Git, Zsh, Tmux, etc.) |
| **Project** | Architecture, development, security, troubleshooting, release notes |

---

## Platform Support

!!! warning "Omarchy Linux only"
    This project is **only supported on Omarchy Linux**. It is not supported on plain Arch, Ubuntu, Fedora, macOS, Windows, or other distros.

---
