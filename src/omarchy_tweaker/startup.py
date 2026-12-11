"""Default startup workflow for invocations without CLI arguments."""

from __future__ import annotations

from collections.abc import Callable

from omarchy_tweaker.functions import ui
from omarchy_tweaker.functions.ai import run_ai_step
from omarchy_tweaker.functions.cleanup import run_cleanup_step
from omarchy_tweaker.functions.containers import run_containers_step
from omarchy_tweaker.functions.directory import run_directory_step
from omarchy_tweaker.functions.dotfiles import run_dotfiles_step
from omarchy_tweaker.functions.hypr import run_hypr_step
from omarchy_tweaker.functions.logger import get_session
from omarchy_tweaker.functions.packages import run_packages_step
from omarchy_tweaker.functions.plugins import run_plugins_step
from omarchy_tweaker.functions.rclone import run_rclone_step
from omarchy_tweaker.functions.scripts import run_scripts_step
from omarchy_tweaker.functions.shutdown import run_shutdown_patch_step as run_shutdown_step
from omarchy_tweaker.functions.snapshot import run_snapshot_step
from omarchy_tweaker.screens.banner import show_banner

DEFAULT_SEQUENCE: tuple[Callable[[], object], ...] = (
    show_banner,
    run_snapshot_step,
    run_directory_step,
    run_cleanup_step,
    run_plugins_step,
    run_scripts_step,
    run_hypr_step,
    run_packages_step,
    run_dotfiles_step,
    run_rclone_step,
    run_containers_step,
    run_ai_step,
    run_shutdown_step,
)


STEP_META: dict[str, tuple[str, str, str]] = {
    "show_banner": ("Welcome", "Show the Omarchy Tweaker banner.", ui.ICONS.sparkles),
    "run_snapshot_step": (
        "System Snapshot",
        "Create an Omarchy restore point before making changes.",
        ui.ICONS.clock,
    ),
    "run_directory_step": (
        "Directories",
        "Create the standard workspace and local storage folders if missing.",
        ui.ICONS.folder_open,
    ),
    "run_cleanup_step": (
        "Cleanup",
        "Review and remove selected Omarchy packages, web apps, TUIs, or wrappers.",
        ui.ICONS.trash,
    ),
    "run_plugins_step": (
        "Plugins",
        "Install selected Omarchy shell plugins and apply bundled config.",
        ui.ICONS.gear,
    ),
    "run_scripts_step": (
        "Scripts",
        "Make bundled helper scripts executable and link them into ~/.local/bin.",
        ui.ICONS.terminal,
    ),
    "run_hypr_step": (
        "Hyprland",
        "Link bundled Hyprland config files and enable workspaces config.",
        ui.ICONS.linux,
    ),
    "run_packages_step": (
        "Packages",
        "Install selected Pacman and AUR packages you want on this system.",
        ui.ICONS.package,
    ),
    "run_dotfiles_step": (
        "Dotfiles",
        "Link bundled configs, generate templates, and prepare SSH/GPG keys.",
        ui.ICONS.dotfiles,
    ),
    "run_rclone_step": (
        "Cloud Storage",
        "Configure rclone remotes and optional systemd mount units.",
        ui.ICONS.cloud,
    ),
    "run_containers_step": (
        "Containers",
        "Prepare Docker Compose projects, env files, and Caddy routes.",
        ui.ICONS.docker,
    ),
    "run_ai_step": (
        "AI Tools",
        "Link bundled AI configs/skills and optionally pull local Ollama models.",
        ui.ICONS.ai,
    ),
    "run_shutdown_step": (
        "Shutdown Fix",
        "Apply optional Intel IOMMU Limine workaround for affected laptops.",
        ui.ICONS.shield,
    ),
    "run_shutdown_patch_step": (
        "Shutdown Fix",
        "Apply optional Intel IOMMU Limine workaround for affected laptops.",
        ui.ICONS.shield,
    ),
}


def _show_startup_plan() -> None:
    """Show a compact overview of the guided startup sequence."""
    steps: list[ui.TreeNode] = []
    for step in DEFAULT_SEQUENCE:
        if step is show_banner:
            continue
        name, description, icon = STEP_META.get(
            step.__name__,
            (
                step.__name__.removeprefix("run_").removesuffix("_step").replace("_", " ").title(),
                "Run this setup step.",
                ui.ICONS.chevron,
            ),
        )
        steps.append(ui.TreeNode(label=f"{icon} {name}  {ui.ICONS.arrow}  {description}"))

    ui.panel(
        "A guided, confirm-before-change flow. You can skip any step.",
        title="Guided Setup",
        subtitle="Default sequence",
        icon=ui.ICONS.rocket,
    )
    ui.tree(ui.TreeNode(label=f"{ui.ICONS.list} Setup plan", children=tuple(steps)), title=None)
    ui.spacer()


def run_default() -> None:
    """Run the default startup functions in order."""
    logger = get_session()
    if logger is not None:
        logger.info("Starting the default startup sequence.")

    total = len(DEFAULT_SEQUENCE)
    plan_shown = False
    for index, step in enumerate(DEFAULT_SEQUENCE, start=1):
        if logger is not None:
            logger.info("Running startup step %s/%s: %s", index, total, step.__name__)
        if step is show_banner:
            step()
            if not plan_shown:
                _show_startup_plan()
                plan_shown = True
            continue

        step_name, _description, _icon = STEP_META.get(
            step.__name__,
            (
                step.__name__.removeprefix("run_").removesuffix("_step").replace("_", " ").title(),
                "Run this setup step.",
                ui.ICONS.chevron,
            ),
        )
        ui.set_step_context(step=index - 1, total=total - 1, name=step_name)
        step()
        ui.clear_step_context()

    if logger is not None:
        logger.info("Default startup sequence completed.")
