---
description: Configure rclone cloud remotes and optional systemd user mounts for Google Drive, OneDrive, Dropbox, and Proton Drive.
icon: material/cloud-sync-outline
subtitle: Cloud storage mounts
---

# Rclone

The `rclone` step configures cloud storage remotes and (optionally) mounts them on boot using systemd **user** mount units.

```bash
uv run omarchy-tweaker rclone
```

---

## What this step can do

- Install `rclone` via `pacman` (if missing, and you confirm)
- Create a new remote (or reuse an existing one)
- Verify the remote with `rclone lsd`
- Create mount directories under `/mnt/<remote>`
- Create a per-remote systemd user mount unit
- Enable and start the mount now
- Create a convenient symlink at `~/.Cloud/<remote>`

---

## Supported providers (current implementation)

| Provider (UI label) | rclone backend | Auth style | Notes |
|---|---|---:|---|
| **Google Drive** | `drive` | OAuth (browser) | Remote name defaults to `GoogleDrive` |
| **Microsoft OneDrive** | `onedrive` | OAuth (browser) | Remote name defaults to `OneDrive` |
| **Dropbox** | `dropbox` | OAuth (browser) | Remote name defaults to `Dropbox` |
| **Proton Drive** | `protondrive` | Username + password/app password (+ optional 2FA) | Credentials stored in rclone config via `rclone obscure` |

---

## End-to-end flow

```mermaid
flowchart TD
    A[Run rclone step] --> B{rclone installed?}
    B -- No --> C{Install with pacman?}
    C -- No --> Z[Skipped]
    C -- Yes --> D[Install rclone]
    B -- Yes --> E["Choose provider"]
    D --> E
    E --> F[Enter remote name]
    F --> G{Remote exists?}
    G -- Yes --> H{Reuse existing?}
    H -- No --> F
    H -- Yes --> I[Verify remote]
    G -- No --> J[Create remote]
    J --> I
    I --> K{Create mount now?}
    K -- No --> Y[Done]
    K -- Yes --> L[Ensure /mnt/<remote> exists]
    L --> M[Write systemd user mount unit]
    M --> N[systemctl --user daemon-reload/enable/start]
    N --> O[Create ~/.Cloud/<remote> symlink]
    O --> Y
```

---

## What gets created

| Item | Location | Purpose |
|---|---|---|
| rclone remote config | `~/.config/rclone/rclone.conf` (default rclone location) | Stores remote auth/config |
| Mount point | `/mnt/<remote>` | Actual mount location |
| systemd mount unit | `~/.config/systemd/user/mnt-<remote>.mount` | Boot/start mount for that remote |
| Convenience symlink | `~/.Cloud/<remote>` | Easy access from your home directory |
| mount point dir | created with `sudo mkdir -p` if missing | Needed before mounting |

---

## Mount behavior (important details)

The generated systemd unit uses `rclone mount` with a VFS cache configuration designed for cloud filesystems.

### Generated mount command (core options)

```bash
rclone mount <remote>: /mnt/<remote> \
  --config /home/<you>/.config/rclone/rclone.conf \
  --vfs-cache-mode full \
  --vfs-cache-max-size 5G \
  --vfs-cache-max-age 72h \
  --vfs-read-chunk-size 32M \
  --vfs-read-chunk-size-limit 1G \
  --buffer-size 32M \
  --dir-cache-time 72h \
  --poll-interval 15s
```

### Why these options are used

| Option | Why it matters |
|---|---|
| `--vfs-cache-mode full` | Better compatibility for apps expecting normal filesystem behavior |
| `--vfs-cache-max-size 5G` | Limits local cache disk usage |
| `--vfs-cache-max-age 72h` | Keeps cache around for a while, then expires |
| `--dir-cache-time 72h` | Reduces repeated directory metadata lookups |
| `--poll-interval 15s` | Checks for remote changes periodically |

---

## Example session (what you’ll see)

```text
󰒍 Rclone
󰋼 Configure rclone remotes and optional systemd mounts.

? Select a cloud storage provider to configure ›
❯ Google Drive
  Microsoft OneDrive
  Dropbox
  Proton Drive

? Enter the remote name [GoogleDrive]
? A web browser will open for rclone OAuth authorization. Continue? (Y/n)
...
✓ Remote 'GoogleDrive' is reachable.
? Create or update a systemd mount for 'GoogleDrive'? (Y/n)
✓ Mounted GoogleDrive at /mnt/GoogleDrive
```

---

## Manual commands (useful for debugging)

```bash
# List configured remotes
rclone listremotes

# Show config (be careful: may contain sensitive info)
rclone config show

# Test a remote
rclone lsd GoogleDrive:

# Check mount unit status
systemctl --user status mnt-GoogleDrive.mount

# Restart a mount
systemctl --user restart mnt-GoogleDrive.mount

# View logs
journalctl --user -u mnt-GoogleDrive.mount -n 100 --no-pager
```

---

## Safety and security notes

- OAuth browser auth is used for Google Drive / OneDrive / Dropbox.
- Proton Drive credentials are passed through `rclone obscure` before `rclone config create`.
- The tool creates mount paths with `sudo` only where needed (`/mnt/...`).
- Mount setup uses **user** systemd units (`systemctl --user`), not system-wide services.
- Re-running is supported (you can reuse existing remotes and update/restart mounts).

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `rclone` install fails | pacman/network issue | Fix package system/network, rerun step |
| OAuth browser flow fails | auth cancelled/network issue | Rerun and complete browser login |
| `Remote ... is not reachable` | bad auth/config/permissions | Run `rclone config show` and `rclone lsd <remote>:` |
| Mount unit fails to start | bad remote name/path/service issue | Check `systemctl --user status ...mount` and `journalctl --user -u ...` |
| Files not visible in `~/.Cloud/<name>` | symlink/mount issue | Verify `/mnt/<name>` is mounted first |
