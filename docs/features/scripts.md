---
description: Make the bundled Omarchy helper scripts executable and link them into ~/.local/bin.
icon: material/link-variant
subtitle: Bundled script linking
mermaid: true
---

# Bundled Scripts

The `scripts` step makes the bundled helper scripts executable and links them into `~/.local/bin/` so you can run them from anywhere in your shell.

```bash
uv run omarchy-tweaker scripts
```

---

## What this step does

1. Discovers bundled scripts from `src/omarchy_tweaker/script/` (or `OMARCHY_TWEAKER_SCRIPTS_DIR` override).
2. Shows the list of scripts and asks for one confirmation.
3. Creates `~/.local/bin/` if needed.
4. Marks each script executable (`chmod` execute bits).
5. Symlinks each script into `~/.local/bin/<script-name>`.
6. Leaves correct symlinks untouched and replaces conflicting same-name paths.

---

## Bundled scripts (current catalog)

| Script | What it is for (from script metadata/usage) | Example |
|---|---|---|
| `create-vm` | QEMU/KVM VM + instant Linux sandbox manager (create/start/ssh/snapshot/port-forward etc.) | `create-vm --help` |
| `macos-vm` | macOS VM helper | `macos-vm --help` |
| `setup-security-fingerprint` | Fingerprint authentication setup helper (TTY/login/sudo/polkit as supported) | `setup-security-fingerprint --help` |
| `snapshot` | Snapper snapshot helper (list/create/rollback/cleanup/info) | `snapshot help` |
| `windows-vm` | Windows VM helper (RDP-first QEMU/KVM workflow) | `windows-vm --help` |

!!! note "Script behavior is script-specific"
    Omarchy Tweaker only installs/links these scripts. Their internal options and dependencies come from the scripts themselves.

---

## Install flow

```mermaid
flowchart TD
    A[Run scripts step] --> B[Discover bundled scripts]
    B --> C{Any scripts found?}
    C -- No --> D[Skip with warning]
    C -- Yes --> E[Show script list]
    E --> F{Confirm link into ~/.local/bin?}
    F -- No --> G[Skip]
    F -- Yes --> H[Create ~/.local/bin]
    H --> I[Make scripts executable]
    I --> J[Create/renew symlinks]
    J --> K[Summary]
```

---

## Safety and idempotency

| Case | Result |
|---|---|
| Correct symlink already exists | Left alone |
| Destination path is missing | New symlink created |
| Destination exists but points elsewhere / is another file | Replaced with correct symlink |
| No interactive terminal | Step skips (won't guess) |
| Script source dir missing/empty | Step skips with warning |

---

## Common examples

```bash
# Install/link all bundled scripts
uv run omarchy-tweaker scripts

# Then use them
create-vm list
snapshot list
setup-security-fingerprint
```

### `PATH` tip

If `~/.local/bin` is not in your `PATH`, add it in your shell config (the bundled Zsh setup already includes local bin paths).

```bash
echo "$PATH" | tr ':' '\n' | grep "$HOME/.local/bin"
```
