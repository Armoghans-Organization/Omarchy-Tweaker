"""Application banner screen."""

from __future__ import annotations

from omarchy_tweaker.functions import ui


def show_banner() -> None:
    """Clear the screen and display the application banner."""
    ui.clear_screen()
    ui.banner()
    theme_source = ui.get_theme_source()
    if theme_source is not None:
        ui.info(f"{ui.ICONS.palette} Theme matched: current Omarchy colors loaded")
        ui.spacer()
