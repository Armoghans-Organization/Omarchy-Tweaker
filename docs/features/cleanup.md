---
description: Safely discover and remove selected Omarchy preinstalled packages, web apps, TUIs, and Mise wrappers.
icon: material/delete-sweep
subtitle: Safe removal workflow
mermaid: true
---

# Cleanup

The `cleanup` step helps you declutter a fresh Omarchy install by removing items you do **not** want. It discovers what is installed first, then removes only what you explicitly select.

```bash
uv run omarchy-tweaker cleanup
```

---

## What it can remove

| Category | How it is discovered | How it is removed |
|---|---|---|
| **Packages** | Checks a fixed Omarchy preinstalled package list against installed pacman packages | `omarchy-pkg-drop <package>` |
| **Web apps** | Scans `~/.local/share/applications/*.desktop` for Omarchy webapp launchers | `omarchy-webapp-remove <name>` |
| **TUIs** | Scans desktop entries for terminal/TUI-style Omarchy launchers | `omarchy-tui-remove <name>` |
| **Mise wrappers** | Scans `~/.local/bin/*` for small scripts containing `mise use -g` | Removes wrapper file + `mise uninstall <tool>` (best effort) |

---

## Fixed package candidates checked by this step

The cleanup command only shows packages from this list that are currently installed:

* `aether`
* `cliamp`
* `kdenlive`
* `lazydocker`
* `libreoffice-fresh`
* `moonlight-qt`
* `obs-studio`
* `obsidian`
* `omacalc`
* `omacut`
* `omawrite`
* `pinta`
* `xournalpp`

---

## Flow

```mermaid
flowchart TD
    A[Start cleanup] --> B[Discover installed candidates]
    B --> C[Show categories and counts]
    C --> D[Select items per category]
    D --> E{Anything selected?}
    E -- No --> F[Skip / no removals]
    E -- Yes --> G[Final confirmation]
    G --> H{Confirmed?}
    H -- No --> I[Cancelled]
    H -- Yes --> J[Remove selected items one by one]
    J --> K[Show removed/failed summary]
```

---

## Safety model

- **Discovery before removal**: you only choose from detected items.
- **Per-category selection**: packages/web apps/TUIs/Mise are selected separately.
- **Final confirmation**: selected items are shown again before removal starts.
- **Selected-only removal**: nothing is removed unless you checked it.
- **Partial-failure reporting**: removed and failed items are reported separately.

!!! warning "Removals are real system changes"
    The step is interactive and selective, but removal actions are not dry-run only. Read the selected list before confirming.

---

## Example

```text
Installed preinstalled apps/packages (3 of 13):
[x] [Package] obsidian
[ ] [Package] pinta
[x] [Webapp] Example App

Continue and remove 2 selected item(s)?
```

Only the checked items are removed.
