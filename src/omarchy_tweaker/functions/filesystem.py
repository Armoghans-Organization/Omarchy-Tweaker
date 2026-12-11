"""Filesystem helpers for safe, idempotent file operations."""

from __future__ import annotations

import os
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Final

BACKUP_TIMESTAMP_FORMAT: Final = "%Y%m%d-%H%M%S"


@dataclass(frozen=True)
class SymlinkResult:
    """Outcome of ensuring a symlink."""

    changed: bool
    backup: Path | None = None


def make_backup_path(path: Path, timestamp: str | None = None) -> Path:
    """Return a unique backup path next to *path*."""
    stamp = timestamp or datetime.now().strftime(BACKUP_TIMESTAMP_FORMAT)
    candidate = path.with_name(f"{path.name}.bak.{stamp}")
    counter = 1
    while candidate.exists() or candidate.is_symlink():
        candidate = path.with_name(f"{path.name}.bak.{stamp}.{os.getpid()}.{counter}")
        counter += 1
    return candidate


def backup_path(path: Path) -> Path:
    """Move *path* to a timestamped backup location and return the backup path."""
    candidate = make_backup_path(path)
    shutil.move(str(path), str(candidate))
    return candidate


def _same_symlink(destination: Path, source: Path) -> bool:
    """Return True when destination is a symlink pointing at source."""
    if not destination.is_symlink():
        return False

    resolved_source = source.resolve(strict=False)

    try:
        link_target = Path(os.readlink(destination))
    except OSError:
        return False

    if not link_target.is_absolute():
        link_target = (destination.parent / link_target).resolve(strict=False)
    else:
        link_target = link_target.resolve(strict=False)
    if link_target == resolved_source:
        return True

    try:
        return destination.resolve(strict=False) == resolved_source
    except OSError:
        return False


def ensure_symlink(
    source: Path,
    destination: Path,
    *,
    backup: bool = False,
    make_parents: bool = True,
    replace_directory: bool = False,
) -> SymlinkResult:
    """Ensure *destination* is a symlink to *source*.

    - Never creates a symlink at the source location.
    - Renews/replaces existing symlinks that point elsewhere (including broken ones).
    - Optionally backs up existing destinations before replacement.
    - Replaces existing destinations when backup is False.

    Args:
        source: The target file/directory the symlink should point to.
        destination: The symlink path to create.
        backup: Back up an existing destination before replacement.
        make_parents: Create destination parent directories as needed.
        replace_directory: When ``backup`` is False, remove an existing real
            directory at the destination. When False, directory conflicts raise.

    Returns:
        SymlinkResult indicating whether a change was made and any backup path.

    Raises:
        FileNotFoundError: If source does not exist.
        IsADirectoryError: If destination is a directory and replacement is not
            allowed.
        OSError: If filesystem operations fail.
    """
    if not source.exists() and not source.is_symlink():
        raise FileNotFoundError(f"Symlink source is missing: {source}")

    resolved_source = source.resolve(strict=False)

    if make_parents:
        destination.parent.mkdir(parents=True, exist_ok=True)

    if _same_symlink(destination, resolved_source):
        return SymlinkResult(changed=False, backup=None)

    backup_path_result: Path | None = None

    if destination.is_symlink() or os.path.lexists(destination):
        if backup:
            backup_path_result = backup_path(destination)
        elif destination.is_dir() and not destination.is_symlink():
            if not replace_directory:
                raise IsADirectoryError(
                    f"Destination is a directory and will not be replaced: {destination}"
                )
            shutil.rmtree(destination)
        else:
            destination.unlink(missing_ok=False)

    try:
        destination.symlink_to(resolved_source)
    except OSError:
        if (
            backup_path_result is not None
            and not destination.exists()
            and not destination.is_symlink()
        ):
            shutil.move(str(backup_path_result), str(destination))
        raise
    return SymlinkResult(changed=True, backup=backup_path_result)
