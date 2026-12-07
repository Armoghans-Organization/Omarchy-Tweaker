"""AI setup command."""

from __future__ import annotations

import typer

from omarchy_tweaker.functions.ai import AIResult, run_ai_step


def ai() -> None:
    """Configure AI tools, shared agent files, and optional Ollama models.

    Raises:
        typer.Exit: If AI setup fails.
    """
    result = run_ai_step()
    if result is AIResult.FAILED:
        raise typer.Exit(code=1)


def register(app: typer.Typer) -> None:
    """Register the ai command.

    Args:
        app: The Typer application to register the command on.
    """
    app.command(
        name="ai",
        help="Configure AI tools, skills, and optional Ollama models.",
    )(ai)
