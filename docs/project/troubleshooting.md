---
description: Common fixes for Omarchy Tweaker setup steps, including packages, dotfiles, containers/Caddy, rclone, Hyprland, AI tools, and docs builds.
icon: material/help-circle
subtitle: Fixes and diagnosis
mermaid: true
---

# Troubleshooting

Common issues and practical fixes for Omarchy Tweaker.

---

## Quick Diagnosis

```mermaid
flowchart TD
    A[Something failed] --> B{Which step?}
    B --> C[Read the error message in UI]
    C --> D[Check the session log]
    D --> E{Missing command/tool?}
    E -- Yes --> F[Install/fix dependency]
    E -- No --> G{Permission/auth issue?}
    G -- Yes --> H[Fix sudo/auth/network login]
    G -- No --> I{Config/path conflict?}
    I -- Yes --> J[Inspect path/symlink/backup]
    I -- No --> K[Re-run only that command]
```

## Fast Checks

```bash
# CLI/help
uv run omarchy-tweaker --help
uv run omarchy-tweaker welcome

# Logs (default location)
ls ~/.local/state/omarchy_tweaker/logs/
tail -n 120 ~/.local/state/omarchy_tweaker/logs/omarchy_tweaker_*.log
```

---

## Common Problems (General)

| Problem | Symptom | Fix |
|---|---|---|
| `omarchy` not found | Snapshot/plugins steps fail early | Run on Omarchy and ensure `omarchy` is installed/in PATH |
| `pacman`/`yay` fails | Package install errors | Check mirrors/network/lock files; rerun `packages` |
| Docker errors | Containers step fails | Install/start Docker; verify `docker compose version` |
| Caddy issues | Routes not active | Check Caddy install/service and rerun containers step |
| Rclone auth fails | Remote setup incomplete | Re-run `rclone` and complete browser auth |
| Dotfile path conflicts | Existing file/symlink mismatch | Re-run dotfiles; let backup/renew logic handle it |
| Permission denied | systemctl/sudo/write failure | Ensure correct permissions and sudo access |

---

## Step-Specific Fixes

### Snapshot / Plugins (`omarchy` missing)

```bash
command -v omarchy
```

- Run Omarchy Tweaker on an actual Omarchy system.
- If `omarchy` is missing from PATH in a custom shell/session, fix the shell environment first.

### Packages (`pacman` / `yay` / sudo)

```bash
pacman --version
yay --version
sudo -v
```

- If pacman is locked by another process, wait for it to finish and retry.
- If AUR installs fail, rerun `uv run omarchy-tweaker packages` and select only the AUR group after fixing `yay`/network issues.

### Dotfiles (symlinks, templates, keys)

```bash
# inspect a destination
ls -la ~/.config/git
ls -la ~/.config/zsh ~/.zshrc
```

Common cases:

- **Wrong symlink target**: rerun `dotfiles`; the tool renews destination links safely.
- **Existing config file**: rerun and confirm replacement; backups are created before replacement.
- **SSH public key exists without private key**: inspect/remove the stray public key manually, then rerun.
- **Passphrase mismatch / bad passphrase**: rerun the step and re-enter the correct passphrase.

### Containers / Caddy

```bash
docker --version
docker compose version
systemctl status caddy
sudo ss -tulpen | rg ':80|:20128|:8080|:8888|:3003|:8010'
```

- If Docker is installed but not running, start Docker and rerun `containers`.
- If a domain does not resolve locally, test with `curl -H 'Host: openwebui.localhost' http://127.0.0.1`.
- If Caddy fails to reload, inspect Caddy logs and the imported container routes block in `/etc/caddy/Caddyfile`.

### Rclone

```bash
rclone version
rclone listremotes
systemctl --user status rclone-<remote>.service
ls -la ~/.Cloud
```

- If browser auth was cancelled, rerun `uv run omarchy-tweaker rclone`.
- If a mount unit fails, inspect `journalctl --user -u rclone-<remote>.service -n 100 --no-pager`.
- If `/mnt` mount creation fails, confirm `sudo` access (rclone mount setup uses sudo for mountpoint prep).

### Hyprland

```bash
ls -la ~/.config/hypr
rg -n 'require\("hypr.workspaces"\)' ~/.config/hypr/hyprland.lua
```

- Re-run `uv run omarchy-tweaker hypr` to relink bundled files and ensure the workspaces require line is present.
- If a file is not linked as expected, check whether a conflicting path exists and rerun.

### AI / Ollama

```bash
ollama --version
ls -la ~/.config/opencode ~/.claude ~/.agent
```

- `ollama pull` failures are often network/disk-space/model-name issues.
- Re-run `uv run omarchy-tweaker ai` and select only config linking (skip model pulls) to isolate the problem.

### Shutdown Patch (Limine)

```bash
ls -l /etc/limine-entry-tool.d/intel-iommu-off.conf
```

- This step is hardware-specific and requires `sudo`.
- If `limine-mkinitcpio` is missing, the config file may be written but initramfs regeneration must be handled manually.

---

## Docs Build Issues

```bash
uv sync --group docs
uv run --group docs poe docs-build
```

- If docs dependencies are missing, sync the `docs` group.
- If a page/nav link breaks, confirm the file exists and is listed correctly in `zensical.toml`.

## Re-run Strategy

Re-run only the failing step instead of the whole flow:

```bash
uv run omarchy-tweaker packages
uv run omarchy-tweaker dotfiles
uv run omarchy-tweaker containers
```

This is usually faster and safer than restarting everything.
