import getpass
import io
import json
import subprocess
import sys
from argparse import Namespace
from unittest.mock import Mock

import pytest

from agent_reach import cli
from agent_reach.config import Config
from agent_reach.stock_research import xueqiu_session


def configure(monkeypatch, *options):
    monkeypatch.setattr(sys, "argv", ["agent-reach", "configure", "xueqiu-session", *options])
    cli.main()


def test_temporary_cookie_overrides_legacy_file(monkeypatch):
    Config().set("xueqiu_cookie", "legacy=fixture")
    monkeypatch.setattr(xueqiu_session, "_windows_token", lambda: None)
    assert xueqiu_session.cookie_header() == "legacy=fixture"
    monkeypatch.setenv("XUEQIU_COOKIE", "temporary=fixture")
    assert xueqiu_session.cookie_header() == "temporary=fixture"


def test_status_does_not_print_session(monkeypatch, capsys):
    monkeypatch.setenv("XUEQIU_COOKIE", "test=sensitive")
    configure(monkeypatch, "--status")
    assert json.loads(capsys.readouterr().out) == {"configured": True}


def test_missing_session_status(monkeypatch, capsys):
    monkeypatch.setattr(xueqiu_session, "_windows_token", lambda: None)
    with pytest.raises(SystemExit, match="3"):
        configure(monkeypatch, "--status")
    assert json.loads(capsys.readouterr().out) == {"configured": False}


def test_refuses_token_argument_without_echo(monkeypatch, capsys):
    with pytest.raises(SystemExit, match="2"):
        configure(monkeypatch, "test-secret")
    output = capsys.readouterr()
    assert "test-secret" not in output.err + output.out


@pytest.mark.parametrize(
    ("options", "configured", "expected_code", "expected_output", "expected_error"),
    [
        ((), False, 0, "Xueqiu session saved in Windows Credential Manager.", ""),
        (("--clear",), True, 0, "Xueqiu session cleared from Windows Credential Manager.", ""),
        (("--status",), True, 0, '{"configured": true}', ""),
        (("--status",), False, 3, '{"configured": false}', ""),
        (("--status",), OSError("fixture-token"), 1, "", "Could not check the Xueqiu session."),
    ],
)
def test_xueqiu_session_ascii_redirection_preserves_result(
    monkeypatch, options, configured, expected_code, expected_output, expected_error
):
    stdout = io.TextIOWrapper(io.BytesIO(), encoding="ascii", write_through=True)
    stderr = io.TextIOWrapper(io.BytesIO(), encoding="ascii", write_through=True)
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(sys, "stdout", stdout)
    monkeypatch.setattr(sys, "stderr", stderr)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(getpass, "getpass", lambda _: "fixture-token")
    save, clear = Mock(), Mock()
    monkeypatch.setattr(xueqiu_session, "save_windows_token", save)
    monkeypatch.setattr(xueqiu_session, "clear_windows_token", clear)
    lookup = Mock(side_effect=[configured])
    monkeypatch.setattr(xueqiu_session, "session_configured", lookup)

    code = 0
    try:
        configure(monkeypatch, *options)
    except SystemExit as exc:
        code = exc.code
    assert code == expected_code
    assert stdout.buffer.getvalue().decode("ascii").strip() == expected_output
    assert stderr.buffer.getvalue().decode("ascii").strip() == expected_error
    assert save.call_count == (not options)
    assert clear.call_count == (options == ("--clear",))
    assert lookup.call_count == (options == ("--status",))


@pytest.mark.parametrize("dry_run,keep_config,cleared", [
    (True, False, False),
    (False, True, False),
    (False, False, True),
])
def test_windows_uninstall_respects_keep_config_and_dry_run(monkeypatch, dry_run, keep_config, cleared):
    calls = []
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr("shutil.which", lambda _: None)
    monkeypatch.setattr(xueqiu_session, "clear_windows_token", lambda: calls.append(True) or True)
    cli._cmd_uninstall(Namespace(dry_run=dry_run, keep_config=keep_config))
    assert bool(calls) == cleared


@pytest.mark.skipif(sys.platform != "win32", reason="Windows Credential Manager")
def test_windows_session_is_available_to_another_process_and_can_be_cleared(
    monkeypatch, capsys, isolated_home,
):
    # conftest assigns a unique target for each test. The child reads just this target.
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(getpass, "getpass", lambda _: "synthetic-token")
    try:
        configure(monkeypatch)
        assert xueqiu_session.cookie_header() == "xq_a_token=synthetic-token"
        check = (
            "import sys; from agent_reach.stock_research import xueqiu_session as s; "
            "s._TARGET = sys.argv[1]; assert s.cookie_header() == 'xq_a_token=synthetic-token'"
        )
        subprocess.run([sys.executable, "-c", check, xueqiu_session._TARGET], check=True)
    finally:
        configure(monkeypatch, "--clear")
    assert not xueqiu_session.session_configured()
    assert not (isolated_home / ".agent-reach").exists()
    output = capsys.readouterr()
    assert "synthetic-token" not in output.err + output.out


@pytest.mark.skipif(sys.platform != "win32", reason="Windows Credential Manager")
def test_refuses_redirected_or_multicookie_input(monkeypatch):
    monkeypatch.setattr(sys.stdin, "isatty", lambda: False)
    with pytest.raises(SystemExit, match="2"):
        configure(monkeypatch)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr(getpass, "getpass", lambda _: "one; other=two")
    with pytest.raises(SystemExit, match="1"):
        configure(monkeypatch)
    assert not xueqiu_session.session_configured()
