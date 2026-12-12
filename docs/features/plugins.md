---
description: Install selected Omarchy shell plugins from the bundled catalog with Omarchy Tweaker.
icon: material/puzzle
subtitle: Shell plugin installation
mermaid: true
---

# Plugins

The `plugins` step installs selected Omarchy shell plugins from a fixed catalog, optionally applies bar positions and patch scripts, and installs the bundled Omarchy shell config.

```bash
uv run omarchy-tweaker plugins
```

---

## What it does

- Reads the plugin catalog from `src/omarchy_tweaker/config/plugins.ini`
- Lets you select which plugins to install
- Installs plugins with `omarchy plugin add <url> --yes --enable`
- Skips plugins that are already installed (by repository URL match)
- Applies optional configured plugin bar position (`left`, `center`, `right`)
- Runs optional patch scripts from `patches/` when configured
- Copies the bundled `src/omarchy_tweaker/config/shell.json` to `~/.config/omarchy/shell.json` (after a successful flow)

---

## Plugin catalog (bundled)

| Plugin | What it is | Position | Patch |
|---|---|---:|---:|
| App Grid | GNOME-style full-screen app grid | default | no |
| Clipboard History | Raycast-style clipboard history | default | no |
| Control Center | Quick-settings hub | center | no |
| Fathom | A depth-based Alt-Tab | default | no |
| Keybindings hint | Shows keyboard shortcut hints | default | yes (`keybindings-helper-plugin.patch`) |
| Kronos | Desktop clock with smooth minute/second orbital rings | left | yes (`kronsh-plugin.patch`) |
| Lock Screen Explorer | Lock screen designs for Omarchy | default | no |
| OmaSettings | One window for every Omarchy settings | default | no |
| Omarchy Switcher | Fast Super+Tab window switching | default | yes (`switcher-plugin.patch`) |
| Radial menu | Theme-aware radial (pie) menu | default | no |
| Spotlight | Raycast-style launcher for Omarchy | default | no |
| Tray | A better system tray for Omarchy | right | no |
| Notification Pulse | Notification inbox for the Omarchy bar | default | no |
| Omarchy Key Prompter | Shows keyboard shortcut instead of menu | default | no |
| Screen Time | Daily screen time per app in your Omarchy bar | default | no |
| Close Guard | Confirmation before Super+W closes a window | default | no |
| Github | Keyboard-friendly GitHub inbox | default | no |
| Agent Activity | Live view of processes started by AI agents | default | no |
| Agent Activity Visualization | Visualization of agent-started processes | default | no |
| OmaWall+ | Wallpaper manager for Omarchy | default | no |

> Source of truth: `src/omarchy_tweaker/config/plugins.ini`

---

## Flow

```mermaid
flowchart TD
    A[Load plugins.ini catalog] --> B[User selects plugins]
    B --> C{Any selected?}
    C -- No --> Z[Skip]
    C -- Yes --> D[Confirm install]
    D --> E[List installed plugins]
    E --> F[For each plugin: install or skip]
    F --> G[Apply position if configured]
    G --> H[Run patch script if configured]
    H --> I[Install bundled shell.json]
    I --> J[Summary]
```

---

## Catalog format (`plugins.ini`)

Each plugin is an INI section:

```ini
[Tray]
name=Tray
url=https://github.com/TyRichards/omarchy-tray.git
description=A better system tray for Omarchy
patch=false
patch-file=none
position=right
```

| Field | Meaning |
|---|---|
| `name` | Display name |
| `url` | Git repository URL used by `omarchy plugin add` |
| `description` | Human-friendly description |
| `patch` | `true/false` (whether a patch script should run) |
| `patch-file` | Script name inside `patches/` (or `none`) |
| `position` | Optional `left` / `center` / `right` bar position |

---

## Safety notes

- Plugins run as unsandboxed code inside `omarchy-shell` (the CLI warns about this before install).
- Install only repositories you trust.
- Already-installed plugins are detected and skipped.
- The step asks for confirmation before making changes.
- Patch scripts are executed only when configured and the patch file is a safe filename.

## Troubleshooting

| Issue | Cause | Fix |
|---|---|---|
| `omarchy` command not found | Not on Omarchy / PATH issue | Run on Omarchy and verify `omarchy` exists |
| Plugin install fails | Network/git/auth/repo issue | Check terminal output, retry, verify URL |
| Patch fails | Patch script or environment issue | Check `patches/` script and logs; rerun step |
| Shell config not applied | Install failed before config stage | Fix the plugin error and rerun |
