"""Shutdown patch command."""

from __future__ import annotations

import typer

from omarchy_tweaker.functions.shutdown import ShutdownPatchResult, run_shutdown_patch_step


def shutdown() -> None:
    """Apply the intel_iommu=off Limine boot workaround.

    Raises:
        typer.Exit: If the patch fails.
    """
    result = run_shutdown_patch_step()
    if result is ShutdownPatchResult.FAILED:
        raise typer.Exit(code=1)


def register(app: typer.Typer) -> None:
    """Register the shutdown command.

    Args:
        app: The Typer application to register the command on.
    """
    app.command(
        name="shutdown",
        help="Apply the intel_iommu=off shutdown/reboot workaround (advanced).",
    )(shutdown)
