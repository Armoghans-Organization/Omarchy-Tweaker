"""Welcome screen and system overview."""

from __future__ import annotations

from rich.text import Text

from omarchy_tweaker.functions import ui
from omarchy_tweaker.functions.system_info import (
    format_duration,
    format_usage,
    get_system_info,
)


def _system_text() -> Text:
    """Build the operating system and hardware summary."""
    info = get_system_info()
    rows = (
        (f"{ui.ICONS.linux} OS", info.os_name),
        (f"{ui.ICONS.gear} Kernel", info.kernel),
        (f"{ui.ICONS.palette} Desktop", info.desktop),
        (
            f"{ui.ICONS.bolt} CPU",
            f"{info.cpu_model} · {info.cpu_threads} threads · {info.architecture}",
        ),
        (f"{ui.ICONS.star} GPU", info.gpu),
        (f"{ui.ICONS.package} Memory", format_usage(info.memory_used, info.memory_total)),
        (f"{ui.ICONS.folder} Disk", format_usage(info.disk_used, info.disk_total)),
        (f"{ui.ICONS.clock} Uptime", format_duration(info.uptime_seconds)),
        (f"{ui.ICONS.tag} Hostname", info.hostname),
    )
    label_width = max(len(label) for label, _ in rows)

    text = Text()
    for index, (label, value) in enumerate(rows):
        if index:
            text.append("\n")
        text.append(f"{label:<{label_width}}  ", style=ui.THEME.muted)
        text.append(value, style=ui.THEME.text)
    return text


def show_welcome() -> None:
    """Display the welcome message and system overview."""
    ui.section(
        "Welcome",
        subtitle="Your Omarchy desktop, under your control.",
        icon=ui.ICONS.sparkles,
    )

    body = Text()
    body.append("A guided setup and maintenance tool for Omarchy.\n\n", style=ui.THEME.text)
    body.append("What you can do\n", style=ui.THEME.primary)
    body.append("  • Create a restore point before changes\n", style=ui.THEME.muted)
    body.append(
        "  • Apply curated dotfiles, packages, plugins, and Hyprland config\n", style=ui.THEME.muted
    )
    body.append(
        "  • Prepare Docker containers, rclone mounts, and helper scripts\n", style=ui.THEME.muted
    )
    body.append("\nTip: ", style=ui.THEME.accent)
    body.append(
        "run with no arguments for the guided setup, or use subcommands for one task.",
        style=ui.THEME.text,
    )

    ui.panel(body, title="Overview", subtitle="What this tool does", icon=ui.ICONS.sparkles)
    ui.panel(
        _system_text(),
        title="System Snapshot",
        subtitle="Detected operating system and hardware",
        icon=ui.ICONS.linux,
    )
    ui.note("Run omarchy-tweaker --help to explore commands.")
