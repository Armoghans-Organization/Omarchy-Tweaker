---
description: Manual browser policy scripts, extension/bookmark exports, and wallpaper bootstrap assets shipped with the repository but not applied by the main CLI flow.
icon: material/folder-open-outline
subtitle: Manual assets and helper scripts
mermaid: true
---

# Miscellaneous Assets

The `miscellaneous/` directory contains helper assets you can apply manually. They are **not** part of the default `omarchy-tweaker` guided sequence and are **not** installed by a dedicated top-level CLI command.

Use them when you want browser policies, browser extension settings, bookmarks, or wallpapers from this repo's personal setup.

---

## What’s Included (Actual Paths)

| Area | Path(s) | Purpose | Applied automatically by CLI? |
|---|---|---|---:|
| Browser policy installers | `miscellaneous/script/brave-browser-policies.sh`, `miscellaneous/script/chrome-browser-policies.sh`, `miscellaneous/script/zen-browser-policies.sh` | Install local managed browser policy JSON files | No |
| Browser extension helper scripts | `miscellaneous/script/*-browser-extensions.sh` | Browser extension helper scripts (manual, inspect before use) | No |
| Browser extension settings exports | `miscellaneous/assets/Darkreader/import.json`, `miscellaneous/assets/Stylus/import.json` | Importable extension settings | No |
| Bookmarks | `miscellaneous/bookmarks/bookmarks.html`, `miscellaneous/bookmarks/bookmarks.json` | Manual bookmark imports | No |
| Wallpaper bootstrap | `miscellaneous/script/wallpapers.sh` | Clone/update a wallpaper repo into `~/Pictures/Wallpapers` | No |

---

## Browser Policy Scripts

### What these scripts do

The Brave/Chrome/Zen policy scripts (`miscellaneous/script/*-browser-policies.sh`) are interactive Bash scripts that:

1. Check for `gum`, `python3`, and `sudo`.
2. Present the policy JSON they will apply.
3. Ask for confirmation before making changes.
4. Detect the correct policy directory for the browser.
5. Back up/merge an existing `omarchy-browser-policies.json` if one already exists (merge preserves unrelated existing keys and overwrites managed keys).
6. Install the policy file with mode `0644`.
7. Print the browser URL to verify policies.

!!! warning "System path changes (privileged)"
    These scripts write under system policy directories (for example `/etc/brave/policies/managed/` or `/etc/opt/chrome/policies/managed/`) and use `sudo`.

### Policy install flow

```mermaid
flowchart TD
    A[Run policy script] --> B[Check dependencies]
    B --> C[Preview policy JSON]
    C --> D{Apply policies?}
    D -- No --> E[Exit without changes]
    D -- Yes --> F[Detect browser policy directory]
    F --> G{Existing omarchy-browser-policies.json?}
    G -- Yes --> H[Read existing JSON and merge keys]
    G -- No --> I[Use bundled policy JSON]
    H --> J[Write merged policy file with sudo]
    I --> J
    J --> K[Show verify URL]
```

### Supported scripts and verify URLs

| Script | Typical policy directory target(s) | Verify URL |
|---|---|---|
| `miscellaneous/script/brave-browser-policies.sh` | `/etc/brave/policies/managed` or `/etc/brave-origin/policies/managed` (auto-detected) | `brave://policy` |
| `miscellaneous/script/chrome-browser-policies.sh` | `/etc/opt/chrome/policies/managed` | `chrome://policy` |
| `miscellaneous/script/zen-browser-policies.sh` | `/etc/zen-browser/policies/managed` or `/etc/zen/policies/managed` | `about:policies` |

### Example usage

```bash
bash miscellaneous/script/brave-browser-policies.sh
bash miscellaneous/script/chrome-browser-policies.sh
bash miscellaneous/script/zen-browser-policies.sh
```

### Good practice before running

- Read the script first and review the embedded JSON.
- Run on a system where that browser is actually installed.
- Keep the backup/merge behavior in mind if you already manage browser policies.

```bash
# inspect before executing
sed -n '1,120p' miscellaneous/script/brave-browser-policies.sh
```

---

## Wallpapers Bootstrap Script

`miscellaneous/script/wallpapers.sh` is a manual helper that clones or updates a wallpapers repository.

### Actual behavior

- Target repo: `https://github.com/Get-Winfig/winfig-wallpaper`
- Target directory: `~/Pictures/Wallpapers`
- Requires: `git` and `gum`
- Clones with `--depth=1` if missing
- If repo exists, fetches and fast-forward merges only when the working tree is clean
- Refuses to overwrite local changes or update a detached HEAD / mismatched origin

```bash
bash miscellaneous/script/wallpapers.sh
```

```mermaid
flowchart TD
    A[Run wallpapers.sh] --> B{~/Pictures/Wallpapers/.git exists?}
    B -- No --> C[Clone repo shallowly]
    B -- Yes --> D[Verify origin + branch]
    D --> E{Local changes?}
    E -- Yes --> F[Stop without updating]
    E -- No --> G{Up to date?}
    G -- Yes --> H[Report up to date]
    G -- No --> I[Fast-forward merge]
```

---

## Bookmarks and Extension Settings (Manual Import)

These are data exports, not executable setup steps:

- `miscellaneous/bookmarks/bookmarks.html` / `bookmarks.json`: import manually in your browser.
- `miscellaneous/assets/Darkreader/import.json`: import in Dark Reader settings.
- `miscellaneous/assets/Stylus/import.json`: import in Stylus settings.

### Manual import checklist

| Asset | Where to import | Notes |
|---|---|---|
| Bookmark HTML/JSON | Browser bookmark manager/import tool | Format support depends on browser |
| Dark Reader JSON | Dark Reader extension options/import | Review existing settings before overwriting |
| Stylus JSON | Stylus extension options/import | Review style IDs/conflicts before importing |

!!! tip "Keep manual assets manual"
    These files are useful reference/config exports. Review them before importing because they may reflect a personal workflow/preferences.
