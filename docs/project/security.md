---
description: Security and safety model for Omarchy Tweaker, including command execution, confirmations, backups, secrets handling, and vulnerability reporting.
icon: material/shield-lock
subtitle: Safety and reporting
mermaid: true
---

# Security

Omarchy Tweaker is a system-touching CLI. Its security model is mostly about **safe local operations**: predictable command execution, explicit confirmations, careful file replacement, and avoiding secret leakage.

---

## Core Safety Principles

- **No silent destructive actions**
- **No shell-string command execution**
- **No secret logging (by design)**
- **User confirmation before risky changes**
- **Destination-safe symlink handling**

## Command Execution Model

The codebase executes external commands via Python `subprocess` using argument lists (not shell command strings).

```mermaid
flowchart LR
    A[Validated args] --> B[subprocess.run with list args]
    B --> C[capture output / timeout / exit code check]
    C --> D[report success or error]
```

### Rules used in the project

- Use `subprocess.run([...])` (argument list)
- Avoid `shell=True`
- Handle non-zero exit codes explicitly
- Use timeouts for command execution
- Prefer visible command progress/terminal output for long-running operations

## Confirmations and Destructive Actions

Omarchy Tweaker asks for confirmation before meaningful system changes.

Examples include:

- creating a snapshot (runs a system command)
- removing selected cleanup items
- installing packages/plugins
- applying symlink/config changes
- starting/enabling services or containers
- applying the shutdown boot workaround

!!! warning "Some steps are intentionally destructive when confirmed"
    Cleanup removes selected packages/apps. The shutdown patch modifies boot configuration. These are supported features, but they are confirmation-gated.

## File Operations and Symlink Safety

File operations are designed to be explicit and recoverable.

| Area | Safety behavior |
|---|---|
| Dotfiles/templates | Existing destinations can be backed up before replacement; templates are rewritten only when content changes |
| Symlinks | Links are created at the **destination** path; correct existing links are left unchanged; wrong links can be renewed |
| Directories | Created only when missing (after confirmation in the directories step) |
| Permissions | Secret template outputs (e.g. Zsh secrets file) are chmod `0600`; SSH/GPG-related dirs/files use restrictive modes where applicable |

### Backup naming

Backups are created next to the destination with timestamped names such as:

```text
~/.config/git/config.bak.20261212-153045
```

## Secrets & Sensitive Data

- Secret-like prompt values (keys/tokens/passwords/passphrases) are requested using hidden/password prompts in the UI.
- Generated secret files (such as `~/.secrets.zsh`) are written locally and permission-restricted.
- SSH/GPG key setup does not overwrite existing private keys.
- The project avoids logging secret values; logs focus on actions/outcomes.

!!! note "Local logs still exist"
    Session logs are written to the local state directory for troubleshooting. They are intended for operational debugging, not for storing secrets.

## Privileged Operations

Some actions require `sudo` (package installs, system services, boot config workaround). The app should:

- elevate only for specific commands
- show clear errors on permission/auth failures
- never assume the whole process is running as root

## Network / Service Changes (User-Confirmed)

Depending on the steps you choose, Omarchy Tweaker may:

- download/install packages (`pacman`/`yay`)
- authenticate to cloud providers via `rclone`
- run Docker Compose and enable/start Caddy
- pull Ollama models

These are normal workflow actions, but they have network/system impact and should be run only when you understand and want them.

## Reporting a Vulnerability

If you discover a security issue, avoid posting secrets/public exploit details in a public issue. Contact the maintainer privately first when possible.

If private contact is not available, open a minimal public issue without sensitive exploit details and request a private follow-up channel.
