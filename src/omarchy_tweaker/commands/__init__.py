"""CLI command modules."""

from __future__ import annotations

import typer

from omarchy_tweaker.commands import (
    ai,
    cleanup,
    containers,
    directory,
    dotfiles,
    hypr,
    packages,
    plugins,
    rclone,
    scripts,
    shutdown,
    snapshot,
    welcome,
)


def register_commands(app: typer.Typer) -> None:
    """Register all application commands on the Typer application.

    Args:
        app: The Typer application to register commands on.
    """
    ai.register(app)
    cleanup.register(app)
    containers.register(app)
    directory.register(app)
    dotfiles.register(app)
    hypr.register(app)
    packages.register(app)
    plugins.register(app)
    rclone.register(app)
    scripts.register(app)
    shutdown.register(app)
    snapshot.register(app)
    welcome.register(app)
