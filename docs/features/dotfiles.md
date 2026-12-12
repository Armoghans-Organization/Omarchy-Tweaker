---
description: How the bundled dotfile catalog system works in Omarchy Tweaker, including confirmations, backups, symlinks, templates, and SSH/GPG key preparation.
icon: material/folder-key
subtitle: Dotfile system
mermaid: true
---

# Dotfiles Workflow

The `dotfiles` command applies bundled dotfile catalogs from the Omarchy Tweaker repository into your home directory. It is interactive, confirmation-driven, and designed to be safe to re-run.

```bash
uv run omarchy-tweaker dotfiles
```

For app-specific notes, use the **Dotfiles Catalog** pages in the sidebar.

---

## What This Step Can Do

- Discover bundled dotfile catalogs in `src/omarchy_tweaker/dotfiles/` (or `OMARCHY_TWEAKER_DOTFILES_DIR` when set).
- Read each catalog's `config.toml`.
- Show what each catalog will link or generate.
- Ask for confirmation **per catalog** before applying it.
- Collect catalog-specific answers (for example Git name/email or Zsh API keys).
- Prepare SSH and GPG keys for catalogs that configure signing/keys (without overwriting existing private keys).
- Create symlinks at destination paths (with backup-before-replacement behavior).
- Render template files into destination paths (for generated configs like Git user identity or Zsh secrets).

!!! note "Interactive only"
    The dotfiles step requires an interactive terminal. In non-interactive mode it is skipped with a warning.

---

## How It Works (Actual Flow)

```mermaid
flowchart TD
    A[Start dotfiles step] --> B[Discover catalogs with config.toml]
    B --> C{Bundles found?}
    C -- No --> Z[Skip: no bundled dotfiles found]
    C -- Yes --> D[For each bundle]
    D --> E[Show links / generated files / key note]
    E --> F{Apply this bundle?}
    F -- No --> G[Skip bundle]
    F -- Yes --> H[Ask configured questions]
    H --> I{Keys configured?}
    I -- Yes --> J[Ask/confirm passphrase once<br/>Create or reuse SSH/GPG keys]
    I -- No --> K[Continue]
    J --> K
    K --> L[Backup + symlink configured files]
    L --> M[Render configured templates]
    M --> N[Bundle complete]
    G --> O{More bundles?}
    N --> O
    O -- Yes --> D
    O -- No --> P[Summary: applied/skipped/failed]
```

### Safety rules (source-backed)

| Rule | Behavior |
|---|---|
| **Per-bundle confirmation** | Each catalog is shown and requires a yes/no confirmation before changes. |
| **Destination-only symlinks** | Links are created at the configured destination path, never at the repo source path. |
| **Backup before replacement** | Existing destination files/symlinks are moved to timestamped `.bak.<timestamp>` backups before replacement. |
| **Existing private keys preserved** | SSH private key is not overwritten if it already exists; GPG key is reused when a matching key already exists. |
| **Template write protection** | Generated files are only rewritten when content changes; existing destination is backed up before overwrite. |
| **Secret handling** | Secret-like answers (key/token/secret/password/passphrase) are prompted as hidden input; generated secret files are chmod `0600` when configured as secret keys. |
| **Idempotent links** | If a destination symlink already points to the correct source, it is left unchanged. |

---

## Bundled Catalogs (Current)

| Catalog | Main destination(s) | What it configures |
|---|---|---|
| `Bat` | `~/.config/bat/config` | Bat theme/config |
| `Foot` | `~/.config/foot/foot.ini` | Foot terminal config |
| `git` | `~/.config/git/*` | Git config, hooks, ignore, templates, rendered user identity, SSH/GPG setup |
| `lazygit` | `~/.config/lazygit/config.yml` | Lazygit UI/config |
| `Tig` | `~/.config/tig/config` | Tig TUI config |
| `Tmux` | `~/.config/tmux/*` | Tmux config + helper scripts |
| `starship` | `~/.config/starship.toml` | Starship prompt config |
| `Superfile` | `~/.config/superfile/*` | Superfile config, hotkeys, theme |
| `VSCode` | `~/.config/Code/User/*` | VS Code user settings/tasks/custom files |
| `Zellij` | `~/.config/zellij/*` | Zellij config, layouts, zextract config |
| `Zsh` | `~/.zshrc`, `~/.config/zsh/*`, `~/.local/bin/*`, `~/.secrets.zsh` | Zsh shell config, libs/functions/scripts, rendered secrets file |

```mermaid
pie showData
    title "Dotfile catalog count by type"
    "Simple symlink catalogs" : 8
    "Template and key setup Git" : 1
    "Template and secrets Zsh" : 1
    "Multi-file app configs" : 1
```

> The chart is a simple grouping view; see the table above for exact catalog names and destinations.

---

## Catalog `config.toml` Format

Each catalog lives in `src/omarchy_tweaker/dotfiles/<Catalog>/` and contains a `config.toml` plus the files it references.

### Supported sections

| Section | Purpose | Example |
|---|---|---|
| `[symlink]` | Maps bundled file/dir name to a destination path | `config = "~/.config/bat/config"` |
| `[ask]` | Prompts the user for values used by templates/keys | `Name = "What is your name?"` |
| `[create]` | Renders a bundled template into a destination path | `user = "~/.config/git/user"` |
| `[keys]` | Configures SSH/GPG key generation/reuse | `ssh_private = "~/.ssh/id_ed25519"` |

### Real examples from the repo

**Simple symlink catalog (`Bat/config.toml`):**

```toml
[symlink]
config = "~/.config/bat/config"
```

**Template + key setup (`git/config.toml`):**

```toml
[symlink]
config = "~/.config/git/config"
catppuccin = "~/.config/git/catppuccin.gitconfig"
gitmessage = "~/.config/git/gitmessage"
ignore = "~/.config/git/ignore"
secret-patterns = "~/.config/git/secret-patterns"
hooks = "~/.config/git/hooks"

[ask]
Name = "What is your name?"
Email = "What is your email?"

[create]
user = "~/.config/git/user"  # Rendered from the bundled `user` template.

[keys]
ssh_private = "~/.ssh/id_ed25519"
ssh_public = "~/.ssh/id_ed25519.pub"
gpg_home = "~/.gnupg"
gpg_public = "~/.config/git/gpg-public-key.asc"
ssh_type = "ed25519"
ssh_rounds = 100
gpg_algorithm = "ed25519"
gpg_usage = "sign"
gpg_expiration = "never"
```

**Template with hidden secret prompts (`Zsh/config.toml`, excerpt):**

```toml
[ask]
OPENROUTER_API_KEY = "What is your OpenRouter API key?"
OPENROUTER_MANAGEMENT_KEY = "What is your OpenRouter Management API key?"
# ... more keys ...

[create]
secrets = "~/.secrets.zsh"
```

!!! warning "Path rules"
    Destination paths in `config.toml` must be non-empty strings and must start with `~/` (or be `~`). Paths that escape the home directory are rejected.

---

## Symlinks, Backups, and Templates

### Symlink behavior

```mermaid
flowchart LR
    A[~/.config/bat/config] -->|symlink| B[repo/src/omarchy_tweaker/dotfiles/Bat/config]
```

- If the destination already points to the correct source: **left unchanged**.
- If the destination exists but is wrong/missing target: it is replaced (and backed up first when using dotfile linking/template replacement paths).
- Parent directories are created as needed.

### Backup naming

Backups are created next to the destination using a timestamped name like:

```text
~/.config/git/config.bak.20261212-153045
```

If a backup name already exists, a unique suffix is added.

### Template rendering

- The template source is a file in the catalog directory (for example `git/user` or `Zsh/secrets`).
- Values come from `[ask]` answers.
- For key-enabled catalogs, the generated GPG fingerprint is also available as `signing_key`.
- If the rendered content already matches the destination file, no rewrite is done.

---

## SSH and GPG Key Setup (When Configured)

This only runs for catalogs that define `[keys]` and are applied by you.

```mermaid
sequenceDiagram
    participant U as You
    participant D as Dotfiles step
    participant SSH as ssh-keygen
    participant GPG as gpg
    U->>D: Apply catalog example Git
    D->>U: Ask name/email
    D->>U: Ask key passphrase + confirmation
    D->>SSH: Create SSH key only if missing
    D->>GPG: Create/reuse GPG signing key
    D->>U: Show public key + fingerprint + export path
```

### SSH behavior

- Uses configured `ssh_private` / `ssh_public` paths.
- Creates `~/.ssh` (or configured parent) with mode `0700`.
- If the private key already exists, it is **not replaced**.
- If the private key exists but the public key is missing, the public key is derived from the private key.
- If the public key exists without the private key, the step fails for that catalog (safety check).

### GPG behavior

- Uses configured `gpg_home` and exports the public key to `gpg_public`.
- Ensures the GPG home directory exists with mode `0700`.
- Reuses an existing matching key (by email/fingerprint lookup) instead of creating a duplicate.
- Exports the ASCII-armored public key after creation/reuse.

### What you still need to do manually

- Copy the SSH public key into GitHub/GitLab (SSH keys).
- Upload the exported GPG public key where needed (Git signing).
- Keep private keys local; Omarchy Tweaker does not upload them.

---

## Examples

### Apply only one catalog

```bash
uv run omarchy-tweaker dotfiles
# Confirm "Yes" for Git, "No" for others
```

### Re-run after updating repo dotfiles

```bash
uv run omarchy-tweaker dotfiles
```

This is useful after you edit bundled files in `src/omarchy_tweaker/dotfiles/`.

### Use a custom dotfiles source (testing/dev)

```bash
OMARCHY_TWEAKER_DOTFILES_DIR=/path/to/dotfiles uv run omarchy-tweaker dotfiles
```

---

## Troubleshooting

| Issue | Likely cause | What to do |
|---|---|---|
| `No bundled dotfiles were found` | Source dir missing/empty or override points wrong place | Check `src/omarchy_tweaker/dotfiles/` or `OMARCHY_TWEAKER_DOTFILES_DIR` |
| Step skipped in CI/non-tty | No interactive terminal | Run in a real terminal session |
| `Key passphrases do not match` | Confirmation mismatch | Re-run and enter the same passphrase twice |
| `SSH public key exists without its private key` | Broken/incomplete key state | Fix/remove the stray public key manually after inspection |
| `Could not derive the existing SSH public key` | Passphrase wrong or key unreadable | Re-run with correct passphrase / inspect key permissions |
| `Dotfile paths must start with '~/': ...` | Invalid `config.toml` path | Fix the catalog config path value |
| Permission error writing destination | Destination/path ownership issue | Check permissions/ownership of target path and parent dirs |

!!! tip "Logs help"
    Omarchy Tweaker also writes session logs to the XDG state directory (or `OMARCHY_TWEAKER_LOG_DIR` override). See **Getting Started** for the log path.
