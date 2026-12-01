"""Offline contract and native file-boundary checks for the producer."""

import argparse
import json
import os
import socket
from hashlib import sha256

import pytest

from agent_reach import announcement_export as exporter


@pytest.fixture
def request_args(tmp_path, monkeypatch):
    def offline(*args, **kwargs):
        pytest.fail("unexpected network")

    monkeypatch.setattr(socket, "getaddrinfo", offline)
    monkeypatch.setattr(socket.socket, "connect", offline)
    return argparse.Namespace(
        ticker="600895.SH",
        session="2024-02-29",
        start="2024-02-22T00:00:00+08:00",
        cutoff="2024-02-29T15:00:00+08:00",
        root=tmp_path,
        fixture=tmp_path / "fixture.json",
        max_requests=1,
        timeout_ms=4000,
    )


def row():
    return {
        "ticker": "600895.SH",
        "publisher": "issuer:600895.SH",
        "document_id": "AGM-2024",
        "version": "r1",
        "url": "https://www.sse.com.cn/disclosure/notice/agm.pdf",
        "published_at": "2024-02-28T10:00:00+08:00",
    }


def fixture(args, rows, outcome="ok"):
    packet = {"contract": "synthetic-sse-directory.v1", "outcome": outcome, "rows": rows}
    args.fixture.write_bytes(json.dumps(packet).encode())


def result(args):
    ticket = exporter.export(args)
    path = args.root / ".myagentsearch" / "attempts" / ticket["attempt"] / "result.json"
    raw = path.read_bytes()
    assert len(raw) <= 8192 and sha256(raw).hexdigest() == ticket["sha256"]
    packet = json.loads(raw)
    assert packet["attempt"] == ticket["attempt"] and packet["status"] == ticket["status"]
    assert packet["external_requests"] == 0
    sidecar = path.with_name("locators.json")
    if packet["status"] == "ok":
        locator_raw = sidecar.read_bytes()
        assert sha256(locator_raw).hexdigest() == packet["locators_sha256"]
        locator_packet = json.loads(locator_raw)
        assert set(locator_packet) == {"contract", "attempt", "source_response_sha256", "locators"}
        assert locator_packet["contract"] == "announcement-locators.v1"
        assert locator_packet["attempt"] == ticket["attempt"]
        assert (
            locator_packet["source_response_sha256"]
            == sha256(args.fixture.read_bytes()).hexdigest()
        )
        assert sorted(locator_packet["locators"]) == packet["candidates"]
    else:
        assert packet["locators_sha256"] is None and not sidecar.exists()
    return path, packet


def test_export_deduplicates_filters_and_hashes_independently(request_args):
    args = request_args
    source = row()
    fixture(
        args,
        [
            source,
            source,
            {**source, "ticker": "600000.SH"},
            {**source, "published_at": "2024-02-29T15:00:01+08:00"},
        ],
    )
    path, packet = result(args)
    wire = b'["announcement-id.v1","600895.SH","issuer:600895.SH","AGM-2024","r1","https://www.sse.com.cn/disclosure/notice/agm.pdf"]'
    assert packet["status"] == "ok"
    assert packet["candidates"] == [sha256(wire).hexdigest()]
    assert packet["mode"] == "offline_fixture"
    locators = json.loads(path.with_name("locators.json").read_bytes())["locators"]
    assert locators == {sha256(wire).hexdigest(): source}
    old = path.read_bytes()
    fixture(args, [], outcome="timeout")
    new, failure = result(args)
    assert failure["status"] == "timeout" and failure["candidates"] == []
    assert new != path and path.read_bytes() == old


@pytest.mark.parametrize(
    ("case", "status"),
    [
        ("empty", "ok"),
        ("missing_version", "invalid_response"),
        ("unapproved_url", "invalid_response"),
        ("duplicate_key", "invalid_response"),
        ("over_bytes", "invalid_response"),
        ("over_candidates", "invalid_response"),
        ("disabled", "unavailable"),
        ("denied", "unavailable"),
        ("ambiguous", "invalid_response"),
        ("invalid_offset", "invalid_response"),
        ("out_of_time", "timeout"),
        ("budget", "budget_exhausted"),
        ("hardlink", "invalid_response"),
    ],
)
def test_closed_envelope_and_failure_cases(request_args, case, status):
    args = request_args
    fixture(args, [])
    if case == "missing_version":
        fixture(args, [{k: v for k, v in row().items() if k != "version"}])
    elif case == "unapproved_url":
        fixture(args, [{**row(), "url": "https://www.sse.com.cn@127.0.0.1/disclosure/a.pdf"}])
    elif case == "duplicate_key":
        args.fixture.write_bytes(
            b'{"contract":"synthetic-sse-directory.v1","outcome":"ok","rows":[],"rows":[]}'
        )
    elif case == "over_bytes":
        args.fixture.write_bytes(b" " * (exporter.MAX_BYTES + 1))
    elif case == "over_candidates":
        fixture(args, [{**row(), "version": str(i)} for i in range(13)])
    elif case == "disabled":
        args.fixture = None
    elif case == "denied":
        fixture(args, [], outcome="unavailable")
    elif case == "out_of_time":
        args.timeout_ms = 0
    elif case == "ambiguous":
        fixture(args, [row(), {**row(), "published_at": "2024-02-28T11:00:00+08:00"}])
    elif case == "invalid_offset":
        fixture(args, [{**row(), "published_at": "2024-02-28T10:00:00+08:60"}])
    elif case == "budget":
        args.max_requests = 0
    elif case == "hardlink":
        os.link(args.fixture, args.fixture.with_name("alias.json"))
    _, packet = result(args)
    assert packet["status"] == status and packet["candidates"] == []


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("ticker", "000001.SZ"),
        ("ticker", "000001.SH"),
        ("start", "2024-02-21T00:00:00+08:00"),
        ("cutoff", "2024-02-29T15:00:01+08:00"),
        ("max_requests", 2),
        ("timeout_ms", 4001),
    ],
)
def test_invalid_scope_does_not_allocate_attempt(request_args, name, value):
    setattr(request_args, name, value)
    with pytest.raises(ValueError):
        exporter.export(request_args)
    assert not (request_args.root / ".myagentsearch").exists()


def test_read_uses_bound_attempt_and_rechecks_elapsed_time(request_args, monkeypatch):
    ticks = [100.0]
    monkeypatch.setattr(exporter.time, "monotonic", lambda: ticks[0])

    def slow_read(self, request, *, remaining_seconds, maximum_bytes):
        assert len(request.attempt) == 32 and request.ticker == "600895.SH"
        assert remaining_seconds == 4 and maximum_bytes == 64 * 1024
        ticks[0] += 4.001
        return b'{"contract":"synthetic-sse-directory.v1","outcome":"ok","rows":[]}'

    monkeypatch.setattr(exporter.FixtureDirectory, "read", slow_read)
    _, packet = result(request_args)
    assert packet["status"] == "timeout" and not packet["candidates"]


def test_public_cli_ticket(request_args, monkeypatch, capsys):
    import sys

    from agent_reach.cli import main

    args = request_args
    fixture(args, [row()])
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "agent-reach",
            "announcement-export",
            "--ticker",
            args.ticker,
            "--session",
            args.session,
            "--start",
            args.start,
            "--cutoff",
            args.cutoff,
            "--root",
            str(args.root),
            "--fixture",
            str(args.fixture),
        ],
    )
    with pytest.raises(SystemExit) as stopped:
        main()
    assert stopped.value.code == 0
    ticket = json.loads(capsys.readouterr().out)
    raw = (args.root / ".myagentsearch/attempts" / ticket["attempt"] / "result.json").read_bytes()
    assert ticket["sha256"] == sha256(raw).hexdigest()
    assert ticket["status"] == json.loads(raw)["status"] == "ok"


@pytest.mark.parametrize(
    "version",
    [
        "CURRENT",
        "head",
        "Latest",
        "n-a",
        "NA",
        "None",
        "null",
        "unavailable",
        "undefined",
        "UNKNOWN",
        "unspecified",
        "unversioned",
    ],
)
def test_placeholder_is_not_an_official_version(request_args, version):
    fixture(request_args, [{**row(), "version": version}])
    _, packet = result(request_args)
    assert packet["status"] == "invalid_response" and packet["candidates"] == []


@pytest.mark.parametrize(
    "raw", [b"{", b'{"contract":"synthetic-sse-directory.v1","outcome":"unexpected","rows":[]}']
)
def test_zero_deadline_never_reads_even_malformed_fixture(request_args, monkeypatch, raw):
    request_args.fixture.write_bytes(raw)
    request_args.timeout_ms = 0

    def forbidden_read(*args, **kwargs):
        pytest.fail("read after discovery deadline")

    monkeypatch.setattr(exporter.FixtureDirectory, "read", forbidden_read)
    _, packet = result(request_args)
    assert packet["status"] == "timeout" and packet["candidates"] == []


@pytest.mark.skipif(os.name != "posix", reason="POSIX directory descriptors and link publication")
def test_posix_directory_sync_precedes_terminal_result(tmp_path, monkeypatch):
    from agent_reach.announcement_files import publish

    events = []
    mkdir, link, unlink, fsync = os.mkdir, os.link, os.unlink, os.fsync

    def tracked_mkdir(name, mode, *, dir_fd):
        mkdir(name, mode, dir_fd=dir_fd)
        events.append(("mkdir", name, dir_fd))

    def tracked_link(src, dst, *, src_dir_fd, dst_dir_fd, follow_symlinks):
        link(
            src, dst, src_dir_fd=src_dir_fd, dst_dir_fd=dst_dir_fd, follow_symlinks=follow_symlinks
        )
        events.append(("link", dst, dst_dir_fd))

    def tracked_unlink(name, *, dir_fd):
        unlink(name, dir_fd=dir_fd)
        events.append(("unlink", name, dir_fd))

    def tracked_sync(fd):
        fsync(fd)
        events.append(("sync", None, fd))

    attempt = "1" * 32
    with monkeypatch.context() as patch:
        patch.setattr(os, "mkdir", tracked_mkdir)
        patch.setattr(os, "link", tracked_link)
        patch.setattr(os, "unlink", tracked_unlink)
        patch.setattr(os, "fsync", tracked_sync)
        publish(tmp_path, attempt, b"result", b"locators")

    mutations = []
    for i, (operation, name, fd) in enumerate(events):
        if operation != "sync":
            mutations.append((operation, name))
            assert events[i + 1] == ("sync", None, fd)
    assert mutations == [
        ("mkdir", ".myagentsearch"),
        ("mkdir", "attempts"),
        ("mkdir", attempt),
        ("link", "locators.json"),
        ("unlink", "locators.json.tmp"),
        ("link", "result.json"),
        ("unlink", "result.json.tmp"),
    ]
