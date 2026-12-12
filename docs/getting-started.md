---
description: Requirements, installation, first run, logs, and safe usage examples for Omarchy Tweaker.
icon: material/rocket-launch
subtitle: Install and first run
mermaid: true
---

# Getting Started

This guide helps you install, run, and understand Omarchy Tweaker safely on **Omarchy Linux**.

---

## Before You Start

!!! danger "Supported platform"
    Omarchy Tweaker is built for **Omarchy Linux only**. Do not run it on plain Arch, Ubuntu, Fedora, macOS, Windows, or other systems.

### What you should have

| Requirement | Why it matters | How to check |
|---|---|---|
| Omarchy Linux | The app depends on Omarchy tools/paths/workflow (`omarchy`, Limine layout assumptions, theme paths) | You are running an Omarchy system |
| Python 3.13+ | Project runtime target | `python --version` |
| `uv` | Dependency management and running commands | `uv --version` |
| Git | Clone/update repository | `git --version` |
| `sudo` access | Some steps use privileged system commands (packages, shutdown patch, Caddy/system services) | `sudo -v` |
| Optional: Docker + Compose | Needed for the containers step | `docker --version && docker compose version` |
| Optional: `rclone` | Needed for cloud mount setup | `rclone version` |
| Optional: `ollama` | Needed only if you choose to pull local models | `ollama --version` |

!!! tip "You do not need every optional tool on day one"
    You can run the guided flow and skip steps you are not ready for. Re-run the specific command later.

---

## Installation

### Option A: Run from source (recommended for this repo)

```bash
# 1) Clone
git clone https://github.com/Armoghans-Organization/Omarchy-Tweaker.git ~/.omarchy-tweaker
cd ~/.omarchy-tweaker

# 2) Install dependencies
uv sync

# 3) Run the CLI
uv run omarchy-tweaker
```

### Option B: Run a single step while developing or customizing

```bash
uv run omarchy-tweaker welcome
uv run omarchy-tweaker dotfiles
uv run omarchy-tweaker packages
uv run omarchy-tweaker containers
```

### Option C: Install editable/local package mode (advanced)

```bash
uv tool install --editable .
omarchy-tweaker
```

Use this only if you prefer a tool install over `uv run` from the repo.

---

## First Run: What to Expect

When you run `omarchy-tweaker` with no arguments, it starts the default guided flow.

```mermaid
sequenceDiagram
    autonumber
    participant U as You
    participant CLI as Omarchy Tweaker
    participant OS as Omarchy/System
    U->>CLI: omarchy-tweaker
    CLI->>U: Show banner + setup plan
    loop For each step
        CLI->>U: Explain step + ask confirmation
        alt Confirmed
            CLI->>OS: Run command / link config / install package
            OS-->>CLI: Result
            CLI->>U: Success / warning / error
        else Skipped
            CLI->>U: Step skipped
        end
    end
    CLI->>U: Guided setup complete
```

### The default order (important)

1. **Snapshot** – create a restore point first
2. **Directories** – create standard workspace folders
3. **Cleanup** – remove selected preinstalled apps/packages
4. **Plugins** – install selected Omarchy shell plugins
5. **Scripts** – link bundled helper scripts into `~/.local/bin`
6. **Hyprland** – link bundled Hypr config
7. **Packages** – install selected Pacman/AUR packages
8. **Dotfiles** – link configs, render templates, prepare SSH/GPG keys
9. **Rclone** – configure cloud remotes/mounts
10. **Containers** – set up Docker Compose apps + Caddy
11. **AI** – link AI configs and optionally pull Ollama models
12. **Shutdown Patch** – optional Intel IOMMU workaround

---

## Safe Usage Examples

### Example 1: Full guided setup (fresh machine)

```bash
uv run omarchy-tweaker
```

**Good for:** first-time setup, or when you want the full opinionated bootstrap.

### Example 2: Only apply dotfiles

```bash
uv run omarchy-tweaker dotfiles
```

**What happens:**

* you pick which dotfile catalogs to apply
* existing destination files may be backed up before replacement
* symlinks are created at the destination (never at the source)
* templates (like Git user config / Zsh secrets) are rendered from prompts

### Example 3: Install only packages

```bash
uv run omarchy-tweaker packages
```

**What happens:**

* you see fixed package groups (Pacman/AUR)
* you select what you want
* install commands run with visible progress/terminal output

### Example 4: Set up only local containers and Caddy routes

```bash
uv run omarchy-tweaker containers
```

**What happens:**

* you select container apps (Open WebUI, Dockhand, OmniRoute, etc.)
* `.env` files can be created from `.env.example`
* Caddy is configured/reloaded and local domains like `http://openwebui.localhost` become available

### Example 5: Re-run safely after changes

Most steps are designed to be safe to re-run:

* existing correct symlinks are left alone
* missing directories are created
* already-installed items may be skipped
* confirmations are asked before risky actions

---

## How Confirmations Work

```mermaid
flowchart TD
    A[Step starts] --> B[Panel explains what will happen]
    B --> C{Ask for confirmation}
    C -- No --> D[Skip step / skip item]
    C -- Yes --> E[Show plan / selection]
    E --> F[Execute]
    F --> G{OK?}
    G -- Yes --> H[Success message]
    G -- No --> I[Error message + safe stop for that action]
```

!!! tip "You are always in control"
    If you are unsure, choose **No**. Skipping is safe.

---

## Command Cheat Sheet

| Goal | Command |
|---|---|
| Run full guided setup | `uv run omarchy-tweaker` |
| Show welcome/system screen | `uv run omarchy-tweaker welcome` |
| Create snapshot | `uv run omarchy-tweaker snapshot` |
| Create directories | `uv run omarchy-tweaker directories` |
| Cleanup preinstalled items | `uv run omarchy-tweaker cleanup` |
| Install shell plugins | `uv run omarchy-tweaker plugins` |
| Link bundled scripts | `uv run omarchy-tweaker scripts` |
| Link Hyprland config | `uv run omarchy-tweaker hypr` |
| Install packages | `uv run omarchy-tweaker packages` |
| Apply dotfiles | `uv run omarchy-tweaker dotfiles` |
| Configure rclone | `uv run omarchy-tweaker rclone` |
| Set up containers | `uv run omarchy-tweaker containers` |
| Apply AI configs/models | `uv run omarchy-tweaker ai` |
| Apply shutdown workaround | `uv run omarchy-tweaker shutdown` |

---

## Logs and Runtime Files

Omarchy Tweaker writes a session log for troubleshooting.

| Item | Default location / behavior |
|---|---|
| Log directory | `$XDG_STATE_HOME/omarchy_tweaker/logs/` (or `~/.local/state/omarchy_tweaker/logs/` if `XDG_STATE_HOME` is unset) |
| Log file pattern | `omarchy_tweaker_<timestamp>.log` |
| Override log dir | Set `OMARCHY_TWEAKER_LOG_DIR=/path/to/logs` |
| Theme colors source | `~/.config/omarchy/current/theme/colors.toml` (fallback palette if unavailable) |

Example:

```bash
ls ~/.local/state/omarchy_tweaker/logs/
tail -n 100 ~/.local/state/omarchy_tweaker/logs/omarchy_tweaker_*.log
```

---

## Common First-Run Issues

| Problem | Likely cause | What to do |
|---|---|---|
| `uv: command not found` | uv is not installed | Install uv, then rerun |
| `omarchy ...` command fails | Not on Omarchy / command missing | Verify you are on Omarchy and the command exists |
| Package install fails | Network/mirror/package issue or sudo/auth issue | Check terminal output, retry after fixing system package state |
| Docker step fails | Docker not installed/running | Install/start Docker, then rerun `containers` |
| Caddy routes not reachable | Caddy service/config issue | Re-run `containers` and inspect `systemctl status caddy` |
| Rclone step fails | rclone not installed or auth cancelled | Install rclone and complete remote auth |
| A dotfile destination is unexpected | Existing custom setup | Use backups and review the specific catalog config |

For detailed fixes, see **Project > Troubleshooting**.

---

## Recommended First-Time Approach

```mermaid
journey
    title Recommended first run
    section Prepare
      Read Getting Started: 5: You
      Back up personal configs: 4: You
    section Run
      Start omarchy-tweaker: 5: You
      Accept snapshot step: 5: You
      Review each prompt carefully: 4: You
    section Finish
      Reboot/login if needed: 3: You
      Re-run specific steps for tweaks: 5: You
```

- Start with the full guided run.
- Accept the **snapshot** step.
- For dotfiles/packages, read prompts carefully and select only what you want.
- Re-run individual commands later for adjustments.
