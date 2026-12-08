"""Rclone cloud storage command."""

from __future__ import annotations

import typer

from omarchy_tweaker.functions.rclone import RcloneResult, run_rclone_step


def rclone() -> None:
    """Configure rclone cloud remotes and optional login mounts.

    Raises:
        typer.Exit: If rclone setup fails.
    """
    result = run_rclone_step()
    if result is RcloneResult.FAILED:
        raise typer.Exit(code=1)


def register(app: typer.Typer) -> None:
    """Register the rclone command.

    Args:
        app: The Typer application to register the command on.
    """
    app.command(
        name="rclone",
        help="Configure rclone cloud storage remotes and optional mounts.",
    )(rclone)
