# -*- coding: utf-8 -*-
"""Behavior tests for cross-platform path and remediation helpers."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

from agent_reach.utils import paths


def test_ytdlp_fix_is_executable_and_idempotent(isolated_home, monkeypatch):
    config_root = isolated_home / "O'Brien [test]"
    monkeypatch.setenv("XDG_CONFIG_HOME", str(config_root))
    command = paths.render_ytdlp_fix_command()
    if os.name == "nt":
        shell = shutil.which("pwsh")
        if shell is None:
            pytest.skip("PowerShell 7 is required to exercise the Windows command")
        args = [shell, "-NoProfile", "-Command", command]
    else:
        assert "\n" not in command
        args = ["/bin/sh", "-c", command]
    subprocess.run(args, check=True)
    subprocess.run(args, check=True)

    config = config_root / "yt-dlp" / "config"
    assert config.read_text(encoding="utf-8") == "--js-runtimes node\n"


def test_ytdlp_config_dir_matches_upstream_first_user_location(
    monkeypatch, tmp_path
):
    from yt_dlp.options import get_user_config_dirs

    config_home = tmp_path / "xdg-config"
    monkeypatch.setenv("XDG_CONFIG_HOME", str(config_home))

    expected = Path(next(get_user_config_dirs("yt-dlp")))

    assert paths.get_ytdlp_config_dir() == expected
