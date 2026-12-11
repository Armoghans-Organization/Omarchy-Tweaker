"""Configure local AI tools, skills, and optional Ollama models."""

from __future__ import annotations

import os
import shutil
import subprocess  # nosec B404
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Final

from omarchy_tweaker.functions import ui
from omarchy_tweaker.functions.logger import get_session

AI_DIRECTORY_ENV_VAR: Final = "OMARCHY_TWEAKER_AI_DIR"
OLLAMA_PULL_TIMEOUT_SECONDS: Final = 1800.0

OLLAMA_MODELS: Final[tuple[str, ...]] = (
    "qwen3:1.7b",
    "qwen2.5-coder:1.5b",
    "qwen2.5-coder:0.5b",
    "qwen:0.5b",
    "tinyllama:latest",
    "tinyllama:1.1b",
    "dolphin-phi:2.7b-v2.6-q3_K_S",
)


class AIResult(StrEnum):
    """Outcome of the AI setup step."""

    COMPLETED = "completed"
    SKIPPED = "skipped"
    FAILED = "failed"


@dataclass(frozen=True)
class AIToolSpec:
    """A selectable AI tool configuration bundle."""

    name: str
    description: str
    symlinks: tuple[tuple[Path, Path], ...]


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


def get_ai_source_directory() -> Path:
    """Return the directory containing bundled AI configuration assets."""
    override = os.environ.get(AI_DIRECTORY_ENV_VAR)
    if override:
        return Path(override).expanduser()
    return Path(__file__).resolve().parents[1] / "AI"


def get_agent_directory(home: Path | None = None) -> Path:
    """Return the global agent directory beneath the selected home."""
    base = home if home is not None else Path.home()
    return base / ".agent"


def get_agent_skills_directory(home: Path | None = None) -> Path:
    """Return the global agent skills directory beneath the selected home."""
    return get_agent_directory(home) / "skills"


def get_tool_catalog(
    source: Path,
    home: Path | None = None,
) -> tuple[AIToolSpec, ...]:
    """Return the fixed AI tool configuration catalog."""
    base = home if home is not None else Path.home()
    agents_md = source / "AGENTS.md"
    opencode_dir = source / "opencode"
    claude_dir = source / "claude"
    return (
        AIToolSpec(
            name="OpenCode",
            description="Link OpenCode config and shared AGENTS.md.",
            symlinks=(
                (opencode_dir / "opencode.json", base / ".config" / "opencode" / "opencode.json"),
                (opencode_dir / "cli.json", base / ".config" / "opencode" / "cli.json"),
                (agents_md, base / ".config" / "opencode" / "AGENTS.md"),
            ),
        ),
        AIToolSpec(
            name="Claude Code",
            description="Link Claude settings and shared AGENTS.md.",
            symlinks=(
                (claude_dir / "settings.json", base / ".claude" / "settings.json"),
                (agents_md, base / ".claude" / "AGENTS.md"),
            ),
        ),
    )


def discover_skills(source: Path) -> tuple[Path, ...]:
    """Return bundled skill directories or files to link into ~/.agent/skills."""
    skills_dir = source / "skills"
    if not skills_dir.is_dir():
        return ()
    return tuple(
        path
        for path in sorted(skills_dir.iterdir())
        if not path.name.startswith(".") and (path.is_dir() or path.is_file())
    )


def ensure_symlink(source: Path, destination: Path) -> bool:
    """Create or replace a symlink pointing at source.

    Returns:
        True if a link was created or replaced, False if it was already correct.

    Raises:
        OSError: If the destination cannot be prepared or linked.
    """
    from omarchy_tweaker.functions.filesystem import ensure_symlink as _ensure_symlink

    result = _ensure_symlink(source, destination, backup=False, replace_directory=True)
    return result.changed


def _link_path(source: Path, destination: Path) -> str | None:
    """Link one path, returning an error message on failure."""
    if not source.exists():
        return f"source is missing: {source}"
    try:
        changed = ensure_symlink(source, destination)
    except OSError as exc:
        return str(exc)
    if changed:
        _log_info("Linked AI config: %s -> %s", destination, source)
    else:
        _log_info("AI config already linked: %s", destination)
    return None


def _run_ollama_pull(model: str) -> tuple[bool, str]:
    """Pull one Ollama model in the virtual terminal with progress."""
    ollama = shutil.which("ollama")
    if ollama is None:
        return False, "ollama was not found on PATH."

    try:
        returncode = ui.run_command_with_progress(
            [ollama, "pull", model],
            title=f"Ollama pull: {model}",
            description=f"Pulling {model}",
            timeout=OLLAMA_PULL_TIMEOUT_SECONDS,
        )
    except FileNotFoundError:
        return False, "ollama was not found on PATH."
    except subprocess.TimeoutExpired:
        return False, f"timed out after {int(OLLAMA_PULL_TIMEOUT_SECONDS)} seconds."
    except OSError as exc:
        return False, str(exc)

    if returncode != 0:
        return False, f"exit status {returncode}"
    return True, ""


def _select_names(title: str, names: Sequence[str], instruction: str) -> tuple[str, ...]:
    selected = ui.checkbox(title, list(names), instruction=instruction)
    return tuple(selected)


def run_ai_step(
    *,
    home: Path | None = None,
    source: Path | None = None,
) -> AIResult:
    """Configure bundled AI assets and optionally install Ollama models."""
    _log_info("AI setup step started.")

    ui.section("AI Tool Setup", icon=ui.ICONS.sparkles)
    ui.subsection(
        "What will happen",
        subtitle="Configure AI tools, shared agent files, and optional local models.",
        icon=ui.ICONS.note,
    )
    ui.bullet_list(
        [
            "Links selected AI tool configs and shared agent skills into your home directory.",
            "Optionally pulls selected local Ollama models (downloads can take time).",
            "Only selected items are changed; conflicting paths may be replaced by symlinks.",
        ],
        icon=ui.ICONS.pointer,
    )
    ui.subsection("Manual install commands (optional)", icon=ui.ICONS.terminal)
    ui.bullet_list(
        [
            "npm install -g @superbased/observer",
            "npx claude-mem install --ide opencode",
        ],
        icon=ui.ICONS.pointer,
    )
    ui.spacer()

    source_dir = source if source is not None else get_ai_source_directory()
    base = home if home is not None else Path.home()
    tools = get_tool_catalog(source_dir, base)
    skills = discover_skills(source_dir)
    agents_md = source_dir / "AGENTS.md"

    if not source_dir.is_dir():
        _log_warning("AI setup skipped: source directory missing: %s", source_dir)
        ui.warning("AI setup skipped: bundled AI assets were not found.")
        return AIResult.SKIPPED

    if not ui.is_interactive():
        _log_info("AI setup skipped: no interactive terminal.")
        ui.warning("AI setup skipped: configuring AI tools requires an interactive terminal.")
        return AIResult.SKIPPED

    failed: list[str] = []
    linked: list[str] = []

    # Global agent files.
    if ui.confirm(
        "Link shared AI agent files (~/.agent/AGENTS.md and skills)?",
        default=True,
        instruction="Existing conflicting paths are replaced with symlinks.",
    ):
        global_links: list[tuple[Path, Path]] = []
        if agents_md.exists():
            global_links.append((agents_md, get_agent_directory(base) / "AGENTS.md"))

        # Link AGENTS.md first.
        for src, dst in global_links:
            error = _link_path(src, dst)
            if error is None:
                ui.success(f"Linked {dst}")
                linked.append(str(dst))
            else:
                failed.append(str(dst))
                _log_error("Could not link %s to %s: %s", src, dst, error)
                ui.error(f"Could not link {dst}: {error}")

        # Link skills: prefer linking the whole skills directory when possible,
        # otherwise link each bundled skill into the existing directory.
        skills_source = source_dir / "skills"
        skills_dest = get_agent_skills_directory(base)
        if not skills_source.is_dir():
            ui.warning("No bundled skills directory was found to link.")
        elif not skills_dest.exists() and not skills_dest.is_symlink():
            error = _link_path(skills_source, skills_dest)
            if error is None:
                ui.success(f"Linked {skills_dest}")
                linked.append(str(skills_dest))
            else:
                failed.append(str(skills_dest))
                _log_error("Could not link %s to %s: %s", skills_source, skills_dest, error)
                ui.error(f"Could not link {skills_dest}: {error}")
        elif skills_dest.is_symlink():
            # If already a symlink (possibly to the bundled dir), normalize it.
            error = _link_path(skills_source, skills_dest)
            if error is None:
                ui.success(f"Linked {skills_dest}")
                linked.append(str(skills_dest))
            else:
                # Fall back to per-skill links inside resolved destination.
                skills_dest_resolved = skills_dest
                if skills_dest_resolved.exists() and skills_dest_resolved.is_dir():
                    for skill in skills:
                        error = _link_path(skill, skills_dest_resolved / skill.name)
                        if error is None:
                            ui.success(f"Linked {skills_dest_resolved / skill.name}")
                            linked.append(str(skills_dest_resolved / skill.name))
                        else:
                            failed.append(str(skills_dest_resolved / skill.name))
                            _log_error("Could not link %s: %s", skill, error)
                            ui.error(f"Could not link {skills_dest_resolved / skill.name}: {error}")
                else:
                    failed.append(str(skills_dest))
                    _log_error(
                        "Could not link skills dir %s to %s: %s",
                        skills_source,
                        skills_dest,
                        error,
                    )
                    ui.error(f"Could not link {skills_dest}: {error}")
        else:
            skills_dest.mkdir(parents=True, exist_ok=True)
            for skill in skills:
                error = _link_path(skill, skills_dest / skill.name)
                if error is None:
                    ui.success(f"Linked {skills_dest / skill.name}")
                    linked.append(str(skills_dest / skill.name))
                else:
                    failed.append(str(skills_dest / skill.name))
                    _log_error(
                        "Could not link %s to %s: %s",
                        skill,
                        skills_dest / skill.name,
                        error,
                    )
                    ui.error(f"Could not link {skills_dest / skill.name}: {error}")
    else:
        _log_info("AI shared agent file linking skipped by the user.")
        ui.info("Skipped shared agent file linking.")

    # Per-tool config linking.
    selected_tools = _select_names(
        "Select AI tools to configure:",
        [tool.name for tool in tools],
        "Space selects, Enter confirms. Selected tools get config symlinks.",
    )
    selected_tool_set = set(selected_tools)
    for tool in tools:
        if tool.name not in selected_tool_set:
            continue
        ui.info(f"Configuring {tool.name}...")
        for src, dst in tool.symlinks:
            error = _link_path(src, dst)
            if error is None:
                ui.success(f"Linked {dst}")
                linked.append(str(dst))
            else:
                failed.append(str(dst))
                _log_error("Could not link %s to %s: %s", src, dst, error)
                ui.error(f"Could not link {dst}: {error}")

    # Ollama models.
    if ui.confirm(
        "Configure Ollama local models?",
        default=False,
        instruction="You will be asked about each model before pulling it.",
    ):
        if shutil.which("ollama") is None:
            msg = "ollama is not installed or not on PATH."
            _log_warning("AI setup: %s", msg)
            ui.warning(f"Ollama model setup skipped: {msg}")
        else:
            selected_models = _select_names(
                "Select Ollama models to pull:",
                list(OLLAMA_MODELS),
                "Space selects, Enter confirms. Models are pulled with `ollama pull`.",
            )
            for model in OLLAMA_MODELS:
                if model not in selected_models:
                    _log_info("Ollama model skipped by user: %s", model)
                    continue
                ui.info(f"Pulling Ollama model: {model}")
                ok, details = _run_ollama_pull(model)
                if ok:
                    _log_info("Ollama model pulled: %s", model)
                    ui.success(f"Pulled {model}.")
                else:
                    failed.append(model)
                    _log_error("Could not pull Ollama model %s: %s", model, details)
                    ui.error(f"Could not pull {model}: {details}")
    else:
        _log_info("Ollama model setup skipped by the user.")
        ui.info("Skipped Ollama model setup.")

    if failed:
        _log_error("AI setup completed with %d failure(s).", len(failed))
        ui.error(f"AI setup finished with {len(failed)} failure(s).")
        return AIResult.FAILED

    if not linked and not selected_tools:
        _log_info("AI setup skipped: nothing selected.")
        ui.info("AI setup skipped. No changes were selected.")
        return AIResult.SKIPPED

    _log_info("AI setup completed.")
    ui.success("AI setup complete.")
    return AIResult.COMPLETED
