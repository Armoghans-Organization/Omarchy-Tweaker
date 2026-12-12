---
description: Install selected Pacman and AUR packages with Omarchy Tweaker.
icon: material/package-variant-closed
subtitle: Package installation
mermaid: true
---

# Packages

The `packages` step installs curated tools/apps from fixed package groups using **pacman** (official repos) and **yay** (AUR).

```bash
uv run omarchy-tweaker packages
```

---

## What it does

- shows two fixed package groups (**Pacman**, **AUR**)
- lets you select packages in each group
- asks for confirmation before each group install
- authenticates `sudo` once before privileged installs
- installs packages with visible command output/progress
- skips unselected groups cleanly

---

## Current package catalog (from code)

### Pacman packages

| Package | Notes |
|---|---|
| `atuin` | shell history tool |
| `brave-origin-bin` | Brave browser package (repo package name as cataloged) |
| `fnm` | Node version manager |
| `git-delta` | diff pager |
| `gitleaks` | secret scanner |
| `go` | Go toolchain |
| `hugo` | static site generator |
| `kdeconnect` | device integration |
| `omarchy-zsh` | Omarchy Zsh package |
| `onefetch` | repo summary tool |
| `onionshare` | secure sharing tool |
| `openvpn` | VPN client |
| `python-pip` | pip |
| `python-pipx` | pipx |
| `python-pytest` | pytest |
| `qemu-full` | QEMU/KVM virtualization |
| `qemu-user-static-binfmt` | binfmt support |
| `qrencode` | QR generator |
| `ripgrep` | fast search |
| `sqlitebrowser` | SQLite GUI |
| `superfile` | TUI file manager |
| `tig` | Git TUI |
| `tldr` | quick command help |
| `ttf-hack-nerd` | Nerd Font |
| `uv` | Python package manager |
| `virt-manager` | VM manager GUI |
| `virt-viewer` | VM viewer |
| `visual-studio-code-bin` | VS Code |
| `zellij` | terminal multiplexer |
| `zen-browser-bin` | Zen Browser |
| `zram-generator` | zram setup tool |
| `rclone` | cloud sync/mount |
| `caddy` | reverse proxy/web server |
| `docker` | container runtime |
| `docker-compose` | compose plugin |
| `docker-buildx` | buildx plugin |

### AUR packages

| Package | Notes |
|---|---|
| `powershell-bin` | PowerShell |
| `cyberchef-web` | CyberChef web app package |
| `anydesk-bin` | AnyDesk |

> This list is defined in `src/omarchy_tweaker/functions/packages.py`. Update docs when the catalog changes.

---

## Install commands used

| Manager | Command |
|---|---|
| Pacman | `sudo pacman -S --noconfirm --needed --noprogressbar <packages...>` |
| AUR (`yay`) | `yay -S --noconfirm --needed --noprogressbar <packages...>` |

`--needed` means already-installed packages are skipped when appropriate.

---

## Flow

```mermaid
flowchart TD
    A[Run packages step] --> B[Select Pacman packages]
    B --> C{Selected?}
    C -- No --> D[Skip group]
    C -- Yes --> E[Confirm + sudo auth]
    E --> F[Install via pacman]
    F --> G[Select AUR packages]
    D --> G
    G --> H{Selected?}
    H -- No --> I[Skip group]
    H -- Yes --> J[Confirm + sudo auth]
    J --> K[Install via yay]
    K --> L[Summary]
    I --> L
```

---

## Notes / troubleshooting

| Issue | What to do |
|---|---|
| `yay` not found | Install yay first, then rerun |
| sudo auth fails | Re-run and authenticate; check sudoers/password |
| package conflicts / mirror issues | Read command output panel, fix system package state, rerun |
| want a smaller install | Select only the packages you need (reruns are fine) |
