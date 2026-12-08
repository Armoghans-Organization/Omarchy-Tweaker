"""Tests for rclone helper functions."""

from __future__ import annotations

from pathlib import Path

from omarchy_tweaker.functions.rclone import (
    RcloneResult,
    _extract_authorize_token,
    _mountpoint_for,
    _normalize_remote_name,
    _render_mount_unit,
    _unit_path,
)


def test_normalize_remote_name() -> None:
    assert _normalize_remote_name("My Drive") == "my-drive"
    assert _normalize_remote_name("  Personal_One  ") == "personal_one"
    assert _normalize_remote_name("weird!!name@@") == "weirdname@@"  # allowed chars kept
    assert _normalize_remote_name("...") == ""


def test_extract_authorize_token_block() -> None:
    output = """
Some intro
Paste the following into your remote machine --->
{"access_token":"abc","refresh_token":"def"}
<---End paste
"""
    assert _extract_authorize_token(output) == '{"access_token":"abc","refresh_token":"def"}'


def test_extract_authorize_token_fallback_json() -> None:
    output = 'noise {"token":"x"} noise'
    assert _extract_authorize_token(output) == '{"token":"x"}'


def test_mountpoint_and_unit_path() -> None:
    assert _mountpoint_for("personal") == Path("/mnt/personal")
    unit = _unit_path("personal")
    assert unit.name == "rclone-personal.service"
    assert unit.parts[-4:] == (".config", "systemd", "user", "rclone-personal.service")


def test_render_mount_unit_contains_expected_values() -> None:
    unit = _render_mount_unit("gdrive", Path("/mnt/gdrive"))
    assert "Description=rclone mount gdrive: at /mnt/gdrive" in unit
    assert "ExecStartPre=/usr/bin/mkdir -p /mnt/gdrive" in unit
    assert "/usr/bin/rclone mount gdrive: /mnt/gdrive" in unit
    assert "--vfs-cache-mode full" in unit
    assert "ExecStop=/bin/fusermount3 -u /mnt/gdrive" in unit
    assert "WantedBy=default.target" in unit


def test_rclone_result_values() -> None:
    assert RcloneResult.COMPLETED.value == "completed"
    assert RcloneResult.SKIPPED.value == "skipped"
    assert RcloneResult.FAILED.value == "failed"
