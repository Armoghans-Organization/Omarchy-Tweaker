---
description: Configure rclone cloud remotes and optional systemd user mounts for Google Drive, OneDrive, Dropbox, and Proton Drive.
icon: material/cloud-sync-outline
subtitle: Cloud storage mounts
---

# Rclone

The `rclone` command configures cloud storage remotes with `rclone` and can optionally mount
them at login using `systemd --user` units.

```bash
omarchy-tweaker rclone
```

!!! info "At a glance"
    - **Also available as:** default startup sequence (after packages)
    - **Requires:** interactive TTY
    - **Mount root:** `/mnt/<remote>`
    - **Home shortcut:** `~/.Cloud/<remote>` (symlink to the mount)
    - **Units:** `~/.config/systemd/user/rclone-<remote>.service`

---

## Supported providers

| Provider | rclone backend | Auth |
|:--|:--|:--|
| Google Drive | `drive` | Browser OAuth (`rclone authorize`) |
| Microsoft OneDrive | `onedrive` | Browser OAuth (`rclone authorize`) |
| Dropbox | `dropbox` | Browser OAuth (`rclone authorize`) |
| Proton Drive | `protondrive` | Username/password (+ optional 2FA) |

---

## What it does

1. Checks that `rclone` is installed; offers `sudo pacman -S --noconfirm --needed rclone` if missing.
2. Warns when `fusermount3` is missing (mounts need `fuse3`).
3. Prompts for accounts to configure.
4. For OAuth providers, runs `rclone authorize <backend>`, captures the token, and creates the remote with `rclone config create --non-interactive`.
5. For Proton Drive, prompts for credentials (password input hidden) and creates the remote.
6. Verifies each remote with `rclone lsd <remote>:`.
7. Optionally creates a mountpoint under `/mnt/<remote>`, creates a `~/.Cloud/<remote>` symlink to it, writes a systemd user unit, runs `daemon-reload`, and enables/starts the mount.

## Mount behavior

When mount setup is selected, each remote gets a user service with VFS caching:

- `--vfs-cache-mode full`
- `--vfs-cache-max-age 72h`
- `--vfs-cache-max-size 5G`
- `--dir-cache-time 1h`
- `--poll-interval 1m`

Manage a mount:

```bash
systemctl --user status rclone-<remote>.service
systemctl --user restart rclone-<remote>.service
systemctl --user stop rclone-<remote>.service
```

---

## Safety notes

- Runs only in an interactive terminal.
- Prompts before installing rclone, configuring accounts, overwriting existing remotes, and creating mounts.
- Uses `sudo` only for package install and creating/chowning `/mnt/<remote>`.
- Secrets (Proton password/2FA, OAuth token) are not logged by the app; rclone stores remote config in its own config.
- Mount units are written to the current user's systemd config directory.
