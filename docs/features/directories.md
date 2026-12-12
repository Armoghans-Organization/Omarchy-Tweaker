---
description: Create the standard workspace directories used by this Omarchy setup.
icon: material/folder-multiple
subtitle: Workspace setup
mermaid: true
---

# Directories

The `directories` step creates a consistent workspace layout in your home directory. It is safe to rerun and never overwrites existing paths.

```bash
uv run omarchy-tweaker directories
```

---

## Directories created

| Path | Purpose |
|---|---|
| `~/Github` | Git repositories |
| `~/Github/Clone` | Cloned external repositories |
| `~/Projects` | Personal projects |
| `~/Projects/Containers` | Container runtime/config working area (used by `containers` step) |
| `~/.ISO` | ISO images |
| `~/.VM` | Virtual machine files |
| `~/.Cloud` | Cloud mount/symlink locations (used by `rclone` step) |

---

## Behavior

```mermaid
flowchart TD
    A[Load fixed directory targets] --> B[Show target table/status]
    B --> C{Missing directories?}
    C -- No --> D[Nothing to create]
    C -- Yes --> E[Ask to create each missing path]
    E --> F{Confirmed?}
    F -- No --> G[Skip that path]
    F -- Yes --> H[mkdir -p path]
    H --> I[Report created/skipped/failed]
```

### Rules

- Existing files/directories are left alone.
- Missing paths are created only after confirmation.
- The step creates parent directories as needed (`mkdir -p` behavior).
- Non-interactive runs skip creation (no guessing).

---

## Why this comes early in the default flow

The default startup order runs `directories` before steps like `containers` and `rclone`, so later steps have predictable locations for data and mounts.
