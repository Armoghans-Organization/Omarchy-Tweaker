"""Configure rclone cloud remotes and optional systemd user mounts."""

from __future__ import annotations

import getpass
import re
import shutil
import subprocess  # nosec B404
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Final

from omarchy_tweaker.functions import ui
from omarchy_tweaker.functions.logger import get_session

RCLONE_INSTALL_TIMEOUT_SECONDS: Final = 900.0
RCLONE_COMMAND_TIMEOUT_SECONDS: Final = 120.0
RCLONE_AUTHORIZE_TIMEOUT_SECONDS: Final = 600.0
MOUNT_ROOT: Final = Path("/mnt")
CLOUD_LINK_ROOT: Final = Path.home() / ".Cloud"
VFS_CACHE_MAX_SIZE: Final = "5G"
VFS_CACHE_MAX_AGE: Final = "72h"

REMOTE_NAME_RE: Final = re.compile(r"[^a-z0-9._@+-]+")


class RcloneResult(StrEnum):
    """Outcome of the rclone setup step."""

    COMPLETED = "completed"
    SKIPPED = "skipped"
    FAILED = "failed"


@dataclass(frozen=True)
class RcloneBackend:
    """A supported rclone backend."""

    label: str
    backend: str
    uses_oauth: bool = True


BACKENDS: Final[tuple[RcloneBackend, ...]] = (
    RcloneBackend("Google Drive", "drive"),
    RcloneBackend("Microsoft OneDrive", "onedrive"),
    RcloneBackend("Dropbox", "dropbox"),
    RcloneBackend("Proton Drive", "protondrive", uses_oauth=False),
)


def _log_error(message: str, *args: object) -> None:
    logger = get_session()
    if logger is not None:
        logger.error(message, *args)


def _log_info(message: str, *args: object) -> None:
    logger = get_session()
    if logger is not None:
        logger.info(message, *args)


def _log_warning(message: str, *args: object) -> None:
    logger = get_session()
    if logger is not None:
        logger.warning(message, *args)


def _run(
    command: list[str],
    *,
    timeout: float = RCLONE_COMMAND_TIMEOUT_SECONDS,
    capture: bool = True,
    input_text: str | None = None,
) -> subprocess.CompletedProcess[str]:
    """Run a command and return the completed process."""
    return subprocess.run(  # nosec B603
        command,
        check=False,
        capture_output=capture,
        text=True,
        input=input_text,
        timeout=timeout,
    )


def _command_output(result: subprocess.CompletedProcess[str]) -> str:
    return ((result.stderr or "") + "\n" + (result.stdout or "")).strip()


def _ensure_sudo() -> bool:
    if shutil.which("sudo") is None:
        return False
    try:
        result = _run(["sudo", "-v"], timeout=120.0)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0


def _install_rclone() -> bool:
    """Install rclone with pacman."""
    pacman = shutil.which("pacman")
    if pacman is None:
        ui.error("pacman was not found; cannot install rclone automatically.")
        return False
    if not _ensure_sudo():
        ui.error("sudo authentication failed; cannot install rclone.")
        return False
    command = ["sudo", pacman, "-S", "--noconfirm", "--needed", "rclone"]
    ui.info("Installing rclone with pacman...")
    try:
        result = _run(command, timeout=RCLONE_INSTALL_TIMEOUT_SECONDS, capture=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        _log_error("rclone install failed: %s", exc)
        ui.error(f"rclone install failed: {exc}")
        return False
    if result.returncode != 0:
        _log_error("rclone install failed with exit status %s", result.returncode)
        ui.error("rclone installation failed.")
        return False
    return shutil.which("rclone") is not None


def _normalize_remote_name(name: str) -> str:
    normalized = name.strip().lower().replace(" ", "-")
    normalized = REMOTE_NAME_RE.sub("", normalized)
    normalized = normalized.strip("-._")
    return normalized


def _list_remotes() -> set[str]:
    rclone = shutil.which("rclone")
    if rclone is None:
        return set()
    try:
        result = _run([rclone, "listremotes"], timeout=30.0)
    except (OSError, subprocess.TimeoutExpired):
        return set()
    if result.returncode != 0:
        return set()
    remotes: set[str] = set()
    for line in result.stdout.splitlines():
        value = line.strip()
        if value.endswith(":"):
            remotes.add(value[:-1])
    return remotes


def _remote_exists(remote: str) -> bool:
    return remote in _list_remotes()


def _delete_remote(remote: str) -> bool:
    rclone = shutil.which("rclone")
    if rclone is None:
        return False
    try:
        result = _run([rclone, "config", "delete", remote], timeout=30.0)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0


def _extract_authorize_token(output: str) -> str:
    """Extract the token block from `rclone authorize` output."""
    lines = output.splitlines()
    capture = False
    token_lines: list[str] = []
    for line in lines:
        if "Paste the following into your remote machine" in line:
            capture = True
            continue
        if "<---End paste" in line:
            break
        if capture:
            token_lines.append(line.rstrip())
    token = "\n".join(token_lines).strip()
    if token:
        return token

    # Fallback: look for a JSON-ish token object.
    match = re.search(r"(\{.*\})", output, flags=re.DOTALL)
    if match:
        return match.group(1).strip()
    return ""


def _authorize_oauth(backend: RcloneBackend) -> str | None:
    """Run rclone authorize and return the token."""
    rclone = shutil.which("rclone")
    if rclone is None:
        ui.error("rclone was not found on PATH.")
        return None

    ui.info("Launching browser authorization...")
    ui.note("Complete the login in your browser, then return here.")
    try:
        result = _run(
            [rclone, "authorize", backend.backend],
            timeout=RCLONE_AUTHORIZE_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        ui.error(f"Authorization timed out for {backend.label}.")
        return None
    except OSError as exc:
        ui.error(f"Could not run rclone authorize: {exc}")
        return None

    output = _command_output(result)
    if result.returncode != 0:
        _log_error("rclone authorize failed for %s: %s", backend.backend, output)
        ui.error(f"Authorization failed for {backend.label}.")
        if output:
            ui.note(output[-500:])
        return None

    token = _extract_authorize_token(output)
    if not token:
        _log_error("Could not extract token from rclone authorize output for %s", backend.backend)
        ui.error("Could not read the authorization token from rclone.")
        return None
    return token


def _create_oauth_remote(remote: str, backend: RcloneBackend, token: str) -> tuple[bool, str]:
    rclone = shutil.which("rclone")
    if rclone is None:
        return False, "rclone was not found on PATH."
    command = [
        rclone,
        "config",
        "create",
        "--non-interactive",
        remote,
        backend.backend,
        "token",
        token,
    ]
    try:
        result = _run(command, timeout=60.0)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)
    if result.returncode != 0:
        return False, _command_output(result) or f"exit status {result.returncode}"
    return True, ""


def _obscure_password(password: str) -> str | None:
    """Obscure a password for rclone config, returning None on failure."""
    rclone = shutil.which("rclone")
    if rclone is None:
        return None
    try:
        result = _run([rclone, "obscure", password], timeout=30.0)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    obscured = (result.stdout or "").strip()
    return obscured or None


def _create_proton_remote(remote: str) -> tuple[bool, str]:
    rclone = shutil.which("rclone")
    if rclone is None:
        return False, "rclone was not found on PATH."

    username = ui.prompt_text(
        "Proton username (email):",
        placeholder="you@proton.me",
        instruction="Used for Proton Drive login.",
    ).strip()
    if not username:
        return False, "Proton username is required."

    password = ui.password("Proton password:", instruction="Input is hidden.")
    if not password:
        return False, "Proton password is required."

    twofa = ui.prompt_text(
        "2FA code (leave blank if none):",
        default="",
        placeholder="optional",
    ).strip()

    obscured = _obscure_password(password)
    command = [
        rclone,
        "config",
        "create",
        "--non-interactive",
        remote,
        "protondrive",
        "username",
        username,
        "password",
        obscured or password,
    ]
    if twofa:
        command.extend(["2fa", twofa])

    try:
        result = _run(command, timeout=60.0)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)
    if result.returncode != 0:
        return False, _command_output(result) or f"exit status {result.returncode}"
    return True, ""


def _verify_remote(remote: str) -> bool:
    rclone = shutil.which("rclone")
    if rclone is None:
        return False
    try:
        result = _run([rclone, "lsd", f"{remote}:"], timeout=60.0)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return result.returncode == 0


def _mountpoint_for(remote: str) -> Path:
    return MOUNT_ROOT / remote


def _unit_path(remote: str) -> Path:
    return Path.home() / ".config" / "systemd" / "user" / f"rclone-{remote}.service"


def _render_mount_unit(remote: str, mountpoint: Path) -> str:
    home = Path.home()
    config = home / ".config" / "rclone" / "rclone.conf"
    return f"""[Unit]
Description=rclone mount {remote}: at {mountpoint}
Documentation=https://rclone.org/commands/rclone_mount/
After=network-online.target
Wants=network-online.target

[Service]
Type=notify
ExecStartPre=/usr/bin/mkdir -p {mountpoint}
ExecStart=/usr/bin/rclone mount {remote}: {mountpoint} \\
    --config {config} \\
    --vfs-cache-mode full \\
    --vfs-cache-max-age {VFS_CACHE_MAX_AGE} \\
    --vfs-cache-max-size {VFS_CACHE_MAX_SIZE} \\
    --dir-cache-time 1h \\
    --poll-interval 1m \\
    --umask 022 \\
    --log-level INFO
ExecStop=/bin/fusermount3 -u {mountpoint}
Restart=on-failure
RestartSec=10

[Install]
WantedBy=default.target
"""


def _cloud_link_for(remote: str) -> Path:
    return CLOUD_LINK_ROOT / remote


def _ensure_cloud_link(remote: str, mountpoint: Path) -> tuple[bool, str]:
    """Create ~/.Cloud/<remote> symlink pointing to /mnt/<remote>."""
    link = _cloud_link_for(remote)
    try:
        CLOUD_LINK_ROOT.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        return False, f"could not create {CLOUD_LINK_ROOT}: {exc}"

    if link.exists() and not link.is_symlink():
        return False, f"{link} exists and is not a symlink; not overwriting"

    try:
        from omarchy_tweaker.functions.filesystem import ensure_symlink

        ensure_symlink(mountpoint, link, backup=False)
    except OSError as exc:
        return False, f"could not create symlink {link}: {exc}"
    return True, ""


def _ensure_mountpoint(mountpoint: Path) -> tuple[bool, str]:
    """Create /mnt/<remote> and make it owned by the current user."""
    if mountpoint.exists() and not mountpoint.is_dir():
        return False, f"{mountpoint} exists but is not a directory"

    if not _ensure_sudo():
        return False, "sudo authentication failed"

    try:
        create = _run(["sudo", "mkdir", "-p", str(mountpoint)], timeout=60.0)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)
    if create.returncode != 0:
        return False, _command_output(create) or "could not create mountpoint"

    user = getpass.getuser()
    try:
        chown = _run(["sudo", "chown", user, str(mountpoint)], timeout=60.0)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)
    if chown.returncode != 0:
        # Non-fatal; mount may still work depending on permissions.
        _log_warning("Could not chown %s to %s: %s", mountpoint, user, _command_output(chown))
    return True, ""


def _systemctl_user(*args: str, timeout: float = 60.0) -> subprocess.CompletedProcess[str]:
    return _run(["systemctl", "--user", *args], timeout=timeout)


def _setup_mount(remote: str) -> tuple[bool, str]:
    """Write and enable a systemd --user mount unit for a remote."""
    mountpoint = _mountpoint_for(remote)
    ok, msg = _ensure_mountpoint(mountpoint)
    if not ok:
        return False, msg

    link_ok, link_msg = _ensure_cloud_link(remote, mountpoint)
    if not link_ok:
        return False, link_msg

    unit = _unit_path(remote)
    try:
        unit.parent.mkdir(parents=True, exist_ok=True)
        unit.write_text(_render_mount_unit(remote, mountpoint), encoding="utf-8")
    except OSError as exc:
        return False, f"could not write unit: {exc}"

    try:
        reload = _systemctl_user("daemon-reload")
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"daemon-reload failed: {exc}"
    if reload.returncode != 0:
        return False, _command_output(reload) or "daemon-reload failed"

    try:
        enable = _systemctl_user("enable", "--now", f"rclone-{remote}.service", timeout=120.0)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"enable/start failed: {exc}"
    if enable.returncode != 0:
        return False, _command_output(enable) or "enable/start failed"
    return True, ""


def _select_backend() -> RcloneBackend | None:
    labels = [b.label for b in BACKENDS] + ["Done"]
    selection = ui.select(
        "Add a cloud account (or finish):",
        labels,
        default="Done",
        instruction="Choose a provider to configure.",
    )
    if selection == "Done":
        return None
    for backend in BACKENDS:
        if backend.label == selection:
            return backend
    return None


def run_rclone_step() -> RcloneResult:
    """Configure rclone remotes and optional systemd user mounts."""
    _log_info("Rclone setup step started.")

    ui.section("Rclone Cloud Storage", icon=ui.ICONS.rocket)
    ui.subsection(
        "What will happen",
        subtitle="Configure cloud remotes and optional systemd mount units.",
        icon=ui.ICONS.note,
    )
    ui.bullet_list(
        [
            "Installs rclone if missing and configures selected cloud remotes.",
            "Verifies each remote, then optionally creates systemd mount units.",
            "Creates /mnt and ~/.Cloud symlinks for mounted remotes when enabled.",
        ],
        icon=ui.ICONS.pointer,
    )
    ui.spacer()

    if not ui.is_interactive():
        _log_info("Rclone setup skipped: no interactive terminal.")
        ui.warning("Rclone setup skipped: an interactive terminal is required.")
        return RcloneResult.SKIPPED

    if shutil.which("rclone") is None:
        ui.warning("rclone is not installed.")
        if not ui.confirm("Install rclone now with pacman?", default=True):
            _log_info("Rclone setup skipped: rclone not installed.")
            ui.info("Rclone setup skipped.")
            return RcloneResult.SKIPPED
        if not _install_rclone():
            return RcloneResult.FAILED
        ui.success("rclone installed.")

    if shutil.which("fusermount3") is None:
        ui.warning(
            "fuse3/fusermount3 is missing; mounts may fail. Install with: sudo pacman -S fuse3"
        )

    if not ui.confirm("Configure cloud storage accounts (rclone)?", default=True):
        _log_info("Rclone setup skipped by the user.")
        ui.info("Rclone setup skipped.")
        return RcloneResult.SKIPPED

    configured: list[str] = []
    failed = False

    while True:
        backend = _select_backend()
        if backend is None:
            break

        nick = ui.prompt_text(
            f"Name for this {backend.label} account:",
            default="personal",
            placeholder="personal",
            instruction="Used as the rclone remote name and mount folder.",
        )
        remote = _normalize_remote_name(nick)
        if not remote:
            ui.warning("A valid account name is required (letters/numbers/.-_@+).")
            continue

        if _remote_exists(remote):
            ui.warning(f"Remote '{remote}' already exists.")
            if not ui.confirm(f"Overwrite remote '{remote}'?", default=False):
                continue
            if not _delete_remote(remote):
                ui.error(f"Could not delete existing remote '{remote}'.")
                failed = True
                continue

        if backend.uses_oauth:
            token = _authorize_oauth(backend)
            if token is None:
                failed = True
                continue
            ok, details = _create_oauth_remote(remote, backend, token)
        else:
            ok, details = _create_proton_remote(remote)

        if not ok:
            _log_error("Failed to configure rclone remote %s: %s", remote, details)
            ui.error(f"Failed to configure {backend.label}: {details}")
            failed = True
            continue

        if _verify_remote(remote):
            ui.success(f"Account ready: {remote}")
        else:
            ui.warning(f"Remote saved but could not be verified: {remote}")
        configured.append(remote)
        _log_info("Configured rclone remote: %s", remote)

    if not configured:
        if failed:
            return RcloneResult.FAILED
        ui.info("No accounts configured.")
        return RcloneResult.SKIPPED

    if ui.confirm(
        "Mount these accounts at login (systemd --user, offline VFS cache)?",
        default=True,
        instruction=(
            f"Mounts: {MOUNT_ROOT}/<account> (file manager) and "
            f"{CLOUD_LINK_ROOT}/<account> (home shortcut)."
        ),
    ):
        enabled = 0
        mount_failed = 0
        for remote in configured:
            ui.info(f"Setting up mount for {remote}...")
            ok, details = _setup_mount(remote)
            if ok:
                enabled += 1
                ui.success(
                    f"Mounted & enabled: {_mountpoint_for(remote)} "
                    f"(linked at {_cloud_link_for(remote)})"
                )
                _log_info("Enabled rclone mount for %s", remote)
            else:
                mount_failed += 1
                failed = True
                _log_error("Failed to enable rclone mount for %s: %s", remote, details)
                ui.error(f"Could not enable mount for {remote}: {details}")
                ui.note(f"Check: systemctl --user status rclone-{remote}.service")

        ui.info(f"Mount root: {MOUNT_ROOT}/<account>")
        ui.info(f"Home links: {CLOUD_LINK_ROOT}/<account>")
        ui.info("Manage: systemctl --user status rclone-<account>.service")
        ui.info("Offline cache: VFS full, up to 5G / 72h.")
        if mount_failed == 0:
            ui.success(f"{enabled} account(s) mounted and set to start at login.")
        else:
            ui.warning(f"{enabled} mounted, {mount_failed} need attention.")
    else:
        ui.info("Mount setup skipped.")

    if failed:
        return RcloneResult.FAILED
    ui.success("Rclone setup complete.")
    return RcloneResult.COMPLETED
