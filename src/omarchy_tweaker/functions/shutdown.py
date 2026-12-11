"""Apply the Intel IOMMU shutdown workaround for affected laptops."""

from __future__ import annotations

import shutil
import subprocess  # nosec B404
from enum import StrEnum
from pathlib import Path
from typing import Final

from omarchy_tweaker.functions import ui
from omarchy_tweaker.functions.logger import get_session

LIMINE_ENTRY_DIR: Final = Path("/etc/limine-entry-tool.d")
IOMMU_CONF_FILE: Final = LIMINE_ENTRY_DIR / "intel-iommu-off.conf"
IOMMU_KERNEL_CMDLINE: Final = 'KERNEL_CMDLINE[default]+=" intel_iommu=off"'
LIMINE_MKINITCPIO: Final = "limine-mkinitcpio"
COMMAND_TIMEOUT_SECONDS: Final = 120.0
MKINITCPIO_TIMEOUT_SECONDS: Final = 600.0


class ShutdownPatchResult(StrEnum):
    """Outcome of the shutdown patch step."""

    APPLIED = "applied"
    SKIPPED = "skipped"
    FAILED = "failed"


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
    timeout: float = COMMAND_TIMEOUT_SECONDS,
    input_text: str | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # nosec B603
        command,
        check=False,
        capture_output=True,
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


def _write_config() -> tuple[bool, str]:
    if not _ensure_sudo():
        return False, "sudo authentication failed"

    try:
        mkdir = _run(["sudo", "mkdir", "-p", str(LIMINE_ENTRY_DIR)])
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"failed to create directory {LIMINE_ENTRY_DIR}: {exc}"
    if mkdir.returncode != 0:
        return False, _command_output(mkdir) or f"failed to create directory {LIMINE_ENTRY_DIR}"

    try:
        write = _run(
            ["sudo", "tee", str(IOMMU_CONF_FILE)],
            input_text=IOMMU_KERNEL_CMDLINE + "\n",
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, f"failed to write config {IOMMU_CONF_FILE}: {exc}"
    if write.returncode != 0:
        return False, _command_output(write) or f"failed to write config {IOMMU_CONF_FILE}"
    return True, ""


def _regenerate_initramfs() -> None:
    mkinitcpio = shutil.which(LIMINE_MKINITCPIO)
    if mkinitcpio is None:
        _log_warning("limine-mkinitcpio not found; initramfs not regenerated.")
        ui.warning("limine-mkinitcpio not found - run it manually after updating.")
        return

    _log_info("Regenerating initramfs with limine-mkinitcpio.")
    ui.info("Regenerating initramfs with limine-mkinitcpio...")
    try:
        returncode = ui.run_command_with_progress(
            ["sudo", LIMINE_MKINITCPIO],
            title="Initramfs",
            description="Regenerating initramfs",
            timeout=MKINITCPIO_TIMEOUT_SECONDS,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        _log_warning("limine-mkinitcpio failed to run: %s", exc)
        ui.warning(f"limine-mkinitcpio failed to run: {exc}")
        return

    if returncode != 0:
        _log_warning("limine-mkinitcpio exited with status %s", returncode)
        ui.warning("limine-mkinitcpio exited with an error. Review the terminal output above.")
        return

    ui.success("Initramfs regenerated.")


def run_shutdown_patch_step() -> ShutdownPatchResult:
    """Apply the intel_iommu=off Limine boot workaround.

    Returns:
        The outcome of the patch step.
    """
    _log_info("Shutdown patch step started.")

    ui.section("Shutdown Patch", icon=ui.ICONS.warning)
    ui.subsection(
        "What will happen",
        subtitle="Optional Limine workaround for laptops with improper shutdown/reboot.",
        icon=ui.ICONS.note,
    )
    ui.bullet_list(
        [
            "Writes a Limine drop-in to disable Intel IOMMU (intel_iommu=off).",
            "Regenerates initramfs when limine-mkinitcpio is available.",
            "Advanced/optional: apply only for affected laptops and after confirmation.",
        ],
        icon=ui.ICONS.pointer,
    )
    ui.spacer()
    ui.info("Intended for laptops like ThinkPad T460 with improper shutdown/reboot.")
    ui.warning("Advanced system-level change: modifies boot configuration.")
    ui.warning("Disables Intel IOMMU (intel_iommu=off); may affect virtualization/passthrough.")
    ui.warning("Apply only for affected laptops. Remove the patch if it does not help.")
    ui.spacer()

    if not ui.is_interactive():
        _log_info("Shutdown patch skipped: no interactive terminal.")
        ui.warning("Shutdown patch skipped: an interactive terminal is required.")
        return ShutdownPatchResult.SKIPPED

    if IOMMU_CONF_FILE.exists():
        ui.warning(f"Already applied: {IOMMU_CONF_FILE}")
        if not ui.confirm("Reapply anyway?", default=False):
            _log_info("Shutdown patch skipped: already applied.")
            return ShutdownPatchResult.SKIPPED

    if not ui.confirm("Apply intel_iommu=off via limine-entry-tool.d?", default=True):
        _log_info("Shutdown patch skipped by the user.")
        ui.warning("Shutdown patch skipped.")
        return ShutdownPatchResult.SKIPPED

    ok, details = _write_config()
    if not ok:
        _log_error("Failed to apply shutdown patch: %s", details)
        ui.error(f"Failed to apply shutdown patch: {details}")
        return ShutdownPatchResult.FAILED

    _log_info("Created shutdown patch config: %s", IOMMU_CONF_FILE)
    ui.success(f"Created: {IOMMU_CONF_FILE}")
    _regenerate_initramfs()
    ui.success("Shutdown patch applied.")
    return ShutdownPatchResult.APPLIED
