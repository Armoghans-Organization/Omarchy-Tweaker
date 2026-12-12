---
description: Complete CLI reference for Omarchy Tweaker, including the default guided sequence, command-by-command behavior, examples, and safety notes.
icon: material/console-line
subtitle: CLI reference
mermaid: true
---

# Commands & CLI Reference

This page documents the Omarchy Tweaker CLI as it is implemented today: the default guided flow, every top-level command, what each command changes, and when to use it.

---

## CLI Overview

Omarchy Tweaker uses a **Typer** command-line interface with **Rich** output and **InquirerPy** prompts.

```bash
uv run omarchy-tweaker --help
uv run omarchy-tweaker <command>
```

### Execution modes

| Mode | Command | What happens |
|---|---|---|
| **Guided mode (default)** | `uv run omarchy-tweaker` | Shows banner + setup plan, then runs the 12-step sequence in order (with confirmations per step) |
| **Single-command mode** | `uv run omarchy-tweaker dotfiles` | Shows banner, then runs only that command |

!!! tip "Re-runnable by design"
    Most steps are safe to re-run. Existing correct symlinks are left alone, some installed items are skipped, and risky actions ask for confirmation.

---

## Command Map

```mermaid
flowchart LR
    A[omarchy-tweaker] --> B[default guided flow]
    A --> C[welcome]
    A --> D[snapshot]
    A --> E[directories]
    A --> F[cleanup]
    A --> G[plugins]
    A --> H[scripts]
    A --> I[hypr]
    A --> J[packages]
    A --> K[dotfiles]
    A --> L[rclone]
    A --> M[containers]
    A --> N[ai]
    A --> O[shutdown]
```

---

## Commands at a Glance

| Command | Purpose | Changes system? | Typical use |
|---|---|---:|---|
| *(no command)* | Run full guided setup | Yes (after confirmations) | Fresh setup / full bootstrap |
| `welcome` | Show welcome panel + system info | No | Quick environment check |
| `snapshot` | Create restore point via Omarchy | Yes | Before tweaks |
| `directories` | Create standard workspace folders | Yes (creates dirs) | Bootstrap filesystem layout |
| `cleanup` | Remove selected preinstalled apps/packages | Yes | Debloat / personalize |
| `plugins` | Install selected Omarchy shell plugins | Yes | Shell customization |
| `scripts` | Link bundled scripts into `~/.local/bin` | Yes | Make helper scripts available |
| `hypr` | Link bundled Hyprland Lua config | Yes | Apply Hyprland config |
| `packages` | Install selected Pacman/AUR packages | Yes | Install tools/apps |
| `dotfiles` | Link configs, render templates, set up keys | Yes | Apply dotfiles |
| `rclone` | Configure remotes and mounts | Yes (can use `sudo`/systemd) | Cloud storage setup |
| `containers` | Prepare/start Docker Compose services | Yes (Docker/Caddy/files) | Local self-hosted services |
| `ai` | Link AI configs and optionally pull models | Yes (optional) | AI tooling setup |
| `shutdown` | Apply Intel IOMMU shutdown workaround | Yes (privileged) | Affected laptop fix |

---

## Default Guided Sequence (No Arguments)

The no-arg run does **not** execute blindly. It shows the banner and a setup plan, then asks before each step.

```mermaid
flowchart TD
    A[omarchy-tweaker] --> P[Show banner + setup plan]
    P --> S1[1 Snapshot]
    S1 --> S2[2 Directories]
    S2 --> S3[3 Cleanup]
    S3 --> S4[4 Plugins]
    S4 --> S5[5 Scripts]
    S5 --> S6[6 Hyprland]
    S6 --> S7[7 Packages]
    S7 --> S8[8 Dotfiles]
    S8 --> S9[9 Rclone]
    S9 --> S10[10 Containers]
    S10 --> S11[11 AI]
    S11 --> S12[12 Shutdown Patch]
    S12 --> Z[Complete]
```

### Why this order

| Step | Why it runs here |
|---|---|
| Snapshot | Gives you a rollback point before changes |
| Directories | Creates common paths used by later workflows |
| Cleanup | Removes unwanted defaults before adding your preferred setup |
| Plugins / Scripts / Hypr | Applies core desktop/shell customizations early |
| Packages | Installs tools many configs/scripts expect |
| Dotfiles | Applies configs/templates after tools are more likely to exist |
| Rclone / Containers / AI | Heavier integrations and optional service setup |
| Shutdown patch | Niche hardware workaround, last and clearly optional |

---

## Global UX Behavior (All Commands)

- **Banner first**: commands display the Omarchy Tweaker banner before running.
- **Step panels**: default flow shows step number, icon, and a plain-language description.
- **No silent destructive actions**: meaningful actions ask for confirmation.
- **Theme-aware styling**: colors come from the current Omarchy theme (`~/.config/omarchy/current/theme/colors.toml`) with safe fallbacks.
- **Rich output**: panels, tables, lists, trees, syntax-highlighted previews, progress bars, and virtual terminal output.
- **Visible command execution**: long-running external commands (pacman/yay, docker/caddy, omarchy, etc.) run with progress/terminal output.

### Common outcomes

| Situation | What you’ll see | Recommended action |
|---|---|---|
| Missing dependency/command | Clear warning/error message | Install/fix the dependency, then rerun only that command |
| User declines prompt | "Skipped" style message | Re-run later when ready |
| Command fails | Error panel/message and logs | Read the message, fix the cause, rerun only that command |
| Partial selection | Only selected items are applied | Re-run the same command to apply more items |

---

## Command Details

## `welcome`

Shows the welcome screen and a system snapshot (OS, distro, kernel, desktop/session, shell, uptime, CPU, GPU, memory, root disk, network/hostname).

```bash
uv run omarchy-tweaker welcome
```

**Use when:** you want to confirm the CLI runs and inspect basic system info before making changes.

---

## `snapshot`

Creates an Omarchy system snapshot restore point.

```bash
uv run omarchy-tweaker snapshot
```

**What it does:**

* Confirms before running.
* Checks that `omarchy` is available.
* Runs `omarchy snapshot create` with visible progress/terminal output.

| Result | Meaning |
|---|---|
| Completed | Snapshot command ran successfully |
| Skipped | You declined, or `omarchy` was not available |
| Failed | The command ran but returned an error |

---

## `directories`

Creates a fixed set of user workspace/storage directories.

```bash
uv run omarchy-tweaker directories
```

### Directories created (if missing)

| Path | Purpose |
|---|---|
| `~/Github` | Git repos |
| `~/Github/Clone` | Cloned external repos |
| `~/Projects` | Personal projects |
| `~/Projects/Containers` | Container project data/config |
| `~/.ISO` | ISO files |
| `~/.VM` | Virtual machine files |
| `~/.Cloud` | Cloud mount symlinks/paths |

**Safety:** asks before creating each missing directory; existing files/directories are left alone.

---

## `cleanup`

Lets you select and remove Omarchy preinstalled packages, web apps, TUIs, and Mise-managed tool wrappers.

```bash
uv run omarchy-tweaker cleanup
```

**What it does:**

* Discovers installed candidates by category.
* Shows category counts and lets you select items to remove.
* Shows a removal plan and asks for confirmation before removal.
* Removes only the selected items.

!!! warning "Destructive by design (but controlled)"
    Cleanup removes selected software. Review the list carefully before confirming.

---

## `plugins`

Installs selected Omarchy shell plugins from a fixed catalog and can apply plugin patches and the bundled Omarchy shell config.

```bash
uv run omarchy-tweaker plugins
```

**What it does:**

* Loads catalog entries from `src/omarchy_tweaker/config/plugins.ini`.
* Shows plugin names/descriptions and lets you multi-select.
* Skips plugins that are already installed (by plugin ID).
* Installs via `omarchy plugin add <url> --yes --enable`.
* Applies configured bar positions (when configured).
* Runs optional patch scripts from `patches/`.
* Replaces `~/.config/omarchy/shell.json` with the bundled config after a successful plugin run.

**Examples of catalog entries:** Battery Bar, CPU Bar, Memory Bar, Weather, Brightness Bar, Pomodoro, Media, Sysmon, Cava.

---

## `scripts`

Links bundled helper scripts into `~/.local/bin`.

```bash
uv run omarchy-tweaker scripts
```

**Bundled scripts (current):** `create-vm`, `macos-vm`, `setup-security-fingerprint`, `snapshot`, `windows-vm`

**What it does:**

* Discovers bundled scripts in `src/omarchy_tweaker/script/`.
* Makes scripts executable.
* Creates `~/.local/bin` if needed.
* Symlinks scripts into `~/.local/bin/<name>`.
* Leaves correct links untouched; replaces conflicting same-name paths.

---

## `hypr`

Links bundled Hyprland Lua config files into `~/.config/hypr` and ensures the workspaces module is required.

```bash
uv run omarchy-tweaker hypr
```

**Bundled files (current):** `bindings.lua`, `input.lua`, `looknfeel.lua`, `workspaces.lua`

**What it does:**

* Shows the bundled file list and asks for confirmation.
* Replaces existing matching files/symlinks for bundled filenames (no backups for this step).
* Ensures `hyprland.lua` contains `require("hypr.workspaces")` (adds it only if missing).

---

## `packages`

Presents fixed package groups (Pacman/AUR) and installs selected packages.

```bash
uv run omarchy-tweaker packages
```

**Package managers used:**

* `pacman` (official repos / system packages)
* `yay` (AUR)

**What it does:**

* Lets you pick package groups and packages.
* Shows the exact package list before install.
* Uses `--noconfirm --needed --noprogressbar` for non-interactive installs and displays progress in the UI.

### Current package groups (high level)

| Group | Examples |
|---|---|
| `Pacman` | `git-delta`, `ripgrep`, `uv`, `docker`, `caddy`, `qemu-full`, `zen-browser-bin`, ... |
| `AUR` | `powershell-bin`, `cyberchef-web`, `anydesk-bin` |

---

## `dotfiles`

Applies bundled dotfile catalogs (symlinks, generated templates, optional SSH/GPG key prep).

```bash
uv run omarchy-tweaker dotfiles
```

**Highlights:**

* Per-catalog confirmation.
* Backups before replacing existing destinations.
* Template rendering (for example Git identity and Zsh secrets).
* SSH/GPG key preparation for configured catalogs (no overwrite of existing private keys).

See **Features > Dotfiles** for the full workflow and catalog format.

---

## `rclone`

Configures rclone remotes and optional systemd **user** mount units.

```bash
uv run omarchy-tweaker rclone
```

**Supports:** Google Drive, OneDrive, Dropbox, Proton Drive.

**What it can do:**

* Install `rclone` with pacman (if missing and you confirm).
* Create/reuse remotes and verify access (`rclone lsd`).
* Create mount units under `/etc/systemd/user/rclone-<remote>.service`.
* Enable/start mounts now.
* Create `~/.Cloud/<remote>` symlinks to `/mnt/<remote>`.

See **Features > Rclone** for mount paths, systemd details, and troubleshooting.

---

## `containers`

Prepares and starts selected Docker Compose container stacks and configures local Caddy routes.

```bash
uv run omarchy-tweaker containers
```

**Can include:**

* `.env` creation from `.env.example` (and generated secrets for configured keys)
* host-side config/data directories and symlinks
* Caddyfile linking and Caddy enable/start
* container name conflict handling (stop/remove/rename choices)
* `docker compose up -d` startup

**Current bundled containers:** Atuin AI Server, Open WebUI, Dockhand, OmniRoute, SnapOtter.

See **Features > Containers** for the full catalog, ports, domains, routes, and OmniRoute notes.

---

## `ai`

Links bundled AI tool configs/skills and can optionally pull Ollama models.

```bash
uv run omarchy-tweaker ai
```

**What it can do:**

* Link selected tool configs:
        1. OpenCode: `~/.config/opencode/opencode.json`, `~/.config/opencode/cli.json`, `~/.config/opencode/AGENTS.md`
        2. Claude Code: `~/.claude/settings.json`, `~/.claude/AGENTS.md`
* Link bundled `AGENTS.md` to `~/.agent/AGENTS.md`.
* Link bundled skills into `~/.agent/skills/<skill>`.
* Optionally run `ollama pull <model>` for selected models.

!!! note "Ollama pulls are optional but heavy"
    Model downloads can take a long time and use significant disk space/bandwidth. The command asks before pulling.

---

## `shutdown`

Applies an optional Intel IOMMU Limine workaround for affected laptops.

```bash
uv run omarchy-tweaker shutdown
```

**What it does:**

* Explains the workaround and asks for confirmation.
* Writes `/etc/limine-entry-tool.d/intel-iommu-off.conf` with `intel_iommu=off`.
* Regenerates initramfs with `limine-mkinitcpio` when available.

!!! warning "Privileged and hardware-specific"
    Only use this if you actually need the workaround. It modifies boot configuration and may affect virtualization/IOMMU use cases.
