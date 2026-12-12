---
description: Link the bundled Hyprland Lua configuration into ~/.config/hypr and load the workspaces module.
icon: material/laptop
subtitle: Hyprland setup
mermaid: true
---

# Hyprland

The `hypr` step links Omarchy Tweaker’s bundled Hyprland Lua configuration files into `~/.config/hypr/` and ensures your Hyprland Lua entrypoint loads the workspaces module.

```bash
uv run omarchy-tweaker hypr
```

---

## Bundled files

| File | Destination | Purpose |
|---|---|---|
| `bindings.lua` | `~/.config/hypr/bindings.lua` | Keybindings and launchers |
| `input.lua` | `~/.config/hypr/input.lua` | Input and gesture settings |
| `looknfeel.lua` | `~/.config/hypr/looknfeel.lua` | Appearance and animations |
| `workspaces.lua` | `~/.config/hypr/workspaces.lua` | Workspaces and window rules |

Source directory (bundled): `src/omarchy_tweaker/hypr/`
Override for testing/custom source: `OMARCHY_TWEAKER_HYPR_DIR`

---

## What the step does

```mermaid
flowchart TD
    A[Run hypr step] --> B[Discover bundled .lua files]
    B --> C{Files found?}
    C -- No --> D[Skip with warning]
    C -- Yes --> E[Show files + confirm]
    E --> F{Confirmed?}
    F -- No --> G[Skip]
    F -- Yes --> H[Create ~/.config/hypr if needed]
    H --> I[Symlink each bundled file]
    I --> J[Check hyprland.lua for workspaces require]
    J --> K{Require present?}
    K -- No --> L[Append require line]
    K -- Yes --> M[Leave file unchanged]
    L --> N[Done]
    M --> N
```

### Exact behaviors

- **Correct symlink already exists**: left alone.
- **Existing file/symlink at destination**: replaced with a symlink to the bundled file (no backup; bundled config is treated as source of truth for these filenames).
- **`hyprland.lua` update**: appends `require("hypr.workspaces")` only when missing (idempotent).
- **No interactive terminal**: step skips (it will not replace config files blindly).

---

## Example

```bash
uv run omarchy-tweaker hypr
```

After linking, your `~/.config/hypr/` will contain symlinks like:

```text
~/.config/hypr/bindings.lua -> .../src/omarchy_tweaker/hypr/bindings.lua
~/.config/hypr/input.lua    -> .../src/omarchy_tweaker/hypr/input.lua
...
```

!!! tip "Re-run after editing bundled configs"
    Since these are symlinks to the repo files, editing the repo copy updates the linked config. Re-running the step is still safe and useful after adding/removing bundled files.
