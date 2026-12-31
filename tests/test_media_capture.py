"""Only invented Reader bytes and injected clocks are used in these tests."""

import io
import json
import os
import socket
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import pytest

from agent_reach import media_capture as news
from agent_reach.channels import web

TICKER = "600895.SH"
DAY = "2024-02-29"
URL = "https://stock.stockstar.com/RB2024022900000001.shtml"
TITLE = "合成测试稿"
BYLINE = "2024-02-29 09:32:00 来源：证券之星"
BODY = "09点31分张江高科（600895）触及涨停板。"
NOW = datetime.fromisoformat("2024-02-29T10:00:00+08:00")


def response(*, url=URL, body=BODY, byline=BYLINE, extra_header="", title=TITLE):
    return (
        f"Title: {title}\n\nURL Source: {url}\n\n{extra_header}Markdown Content:\n"
        f"{title}\n\n{byline}\n\n{body}\n"
    ).encode()


def replay(raw):
    def supply(request, *, timeout, max_bytes):
        return raw

    return supply


def capture(raw, *, now=NOW):
    return news.capture_news(TICKER, DAY, URL, transport=replay(raw), clock=lambda: now)


def export(root, raw):
    return news.export_news(root, TICKER, DAY, URL, transport=replay(raw), clock=lambda: NOW)


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("unexpected network access")

    monkeypatch.setattr(socket, "getaddrinfo", forbidden)
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr(web.urllib.request, "urlopen", forbidden)


def test_reader_request_matches_the_web_channel_and_clock_follows_read(monkeypatch):
    raw = response(extra_header="Published Time: 2030-04-01T13:30:00Z\n\n")
    seen = []

    def old_reader(request, *, timeout):
        seen.append((request.full_url, request.header_items(), request.get_method()))
        assert timeout == 30
        return io.BytesIO(raw)

    with monkeypatch.context() as patch:
        patch.setattr(web.urllib.request, "urlopen", old_reader)
        assert web.WebChannel().read(URL.removeprefix("https://")) == raw.decode()

    calls = []

    def supply(request, *, timeout, max_bytes):
        assert (request.full_url, request.header_items(), request.get_method()) == seen[0]
        assert request.full_url == "https://r.jina.ai/" + URL
        assert dict(request.header_items()) == {"User-agent": web._UA, "Accept": "text/plain"}
        assert request.data is None and 0 < timeout <= 3 and max_bytes == 65536
        calls.append("read")
        return raw

    def clock():
        assert calls == ["read"]
        calls.append("clock")
        return NOW

    packet = json.loads(news.capture_news(TICKER, DAY, URL, transport=supply, clock=clock))
    assert calls == ["read", "clock"]
    for name, module in (("exporter_sha256", news), ("reader_revision", web)):
        assert packet.pop(name) == sha256(Path(module.__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    assert packet == {
        "contract": "personal-analysis-news-capture.v2",
        "reader_response_sha256": sha256(raw).hexdigest(),
        "ticker": TICKER,
        "session": DAY,
        "articles": [{
            "publisher": "stockstar", "url": URL, "ticker": TICKER, "kind": "limit_up_touch",
            "published_local": "2024-02-29 09:32:00", "publication_zone": "Asia/Shanghai",
            "acquired": {"precision": "instant", "value": NOW.isoformat()},
            "body": BODY, "body_sha256": sha256(BODY.encode()).hexdigest(),
        }],
    }


def test_exact_raw_hash_and_late_acquisition():
    at = datetime.fromisoformat("2024-03-01T02:01:02.123456-04:00")
    body = "证券之星2月29日盘中消息，" + BODY
    lf = response(body=body)
    crlf = lf.replace(b"\n", b"\r\n")
    one = json.loads(capture(lf, now=at))
    two = json.loads(capture(crlf, now=at))
    assert one["articles"] == two["articles"]
    assert one["articles"][0]["acquired"] == {"precision": "instant", "value": at.isoformat()}
    assert one["articles"][0]["body"] == body
    assert one["reader_response_sha256"] != two["reader_response_sha256"] == sha256(crlf).hexdigest()


@pytest.mark.parametrize(("ticker", "session", "url"), [
    ("600000.SH", DAY, URL), (TICKER, "20240229", URL),
    (TICKER, DAY, URL.replace("20240229", "20240228")),
    (TICKER, DAY, URL.replace("stock.stockstar.com", "stock.stockstar.com.invalid")),
    (TICKER, DAY, URL.replace("stock.", "test@stock.", 1)), (TICKER, DAY, URL + "?token=fixture"),
    (TICKER, DAY, URL.replace("https:", "http:")), (TICKER, DAY, URL + "#body"),
])
def test_scope_rejected_before_transport(ticker, session, url):
    with pytest.raises(ValueError):
        news.capture_news(ticker, session, url, transport=lambda *a, **kw: pytest.fail("unexpected read"))


@pytest.mark.parametrize("raw", [
    response(url=URL.replace("00000001", "00000002")), response(byline="来源：其他媒体"),
    response(byline="2024-02-29 09:32:00 来源：其他媒体"), response(byline="2024-02-29 来源：证券之星"),
    response(byline="", extra_header="Published Time: 2024-02-29 09:32:00 来源：证券之星\n"),
    response(byline=BYLINE + "\n" + BYLINE), response(byline=BYLINE.replace("02-29", "02-28")),
    response(byline=BYLINE.replace("09:32:00", "15:00:01")),
    response(body=BODY.replace("09点31", "09点33")), response(body=BODY.replace("600895", "600000")),
    response(body="证券之星2月28日盘中消息，" + BODY), response(title=BODY, body="仅有标题"),
    response(body="推荐阅读：" + BODY), response(body="> " + BODY), response(body=BODY + "\n另一条消息"),
    response(body=BODY + "\n" + BODY), response(extra_header=f"URL Source: {URL}\n"),
    response(body="\x00" + BODY), b"\xff", b"x" * 65537, bytearray(response()),
])
def test_ambiguous_or_incomplete_source_is_never_exported(tmp_path, raw):
    with pytest.raises(ValueError):
        export(tmp_path, raw)
    assert not (tmp_path / ".myagentsearch").exists()


@pytest.mark.parametrize("now", [
    NOW.replace(tzinfo=None), NOW.date(), NOW.replace(hour=8),
    NOW.replace(tzinfo=timezone(timedelta(seconds=7))),
])
def test_ineligible_acquisition(now):
    with pytest.raises(ValueError):
        capture(response(), now=now)


@pytest.mark.parametrize(("failure", "expected"), [(OSError, OSError), (TimeoutError, TimeoutError)])
def test_transport_fails_once_and_redacts_error(failure, expected):
    calls = []

    def fail(*args, **kwargs):
        calls.append(1)
        raise failure("private fixture text")

    with pytest.raises(expected) as error:
        news.capture_news(TICKER, DAY, URL, transport=fail, clock=lambda: pytest.fail("unexpected clock"))
    assert "private fixture text" not in str(error.value)
    assert calls == [1]


@pytest.mark.parametrize("ticks", [(1, 4), (1, 1, 4)])
def test_elapsed_time_rejected_without_writing(monkeypatch, tmp_path, ticks):
    clock = iter(ticks)
    monkeypatch.setattr(news, "time", SimpleNamespace(monotonic=lambda: next(clock)))
    with pytest.raises(TimeoutError):
        export(tmp_path, response())
    assert not (tmp_path / ".myagentsearch").exists()


def test_publish_exact_bytes_only_once_under_fixed_digest(tmp_path):
    raw = response()
    expected = capture(raw)
    pin = export(tmp_path, raw)
    assert pin == sha256(expected).hexdigest()
    folder = tmp_path / ".myagentsearch" / "captures"
    path = folder / (pin + ".json")
    assert path.read_bytes() == expected
    with pytest.raises(FileExistsError):
        export(tmp_path, raw)
    assert list(folder.iterdir()) == [path]
    assert path.read_bytes() == expected
    assert not (tmp_path / ".myagentsearch-reviews").exists()


def test_linked_destination_is_never_overwritten(tmp_path):
    raw = response()
    folder = tmp_path / ".myagentsearch" / "captures"
    folder.mkdir(parents=True)
    destination = folder / (sha256(capture(raw)).hexdigest() + ".json")
    outsider = tmp_path / "unrelated-fixture"
    outsider.write_bytes(b"original")
    os.link(outsider, destination)
    with pytest.raises(FileExistsError):
        export(tmp_path, raw)
    assert outsider.read_bytes() == destination.read_bytes() == b"original"
    assert list(folder.iterdir()) == [destination]


def test_default_clock_records_read_completion():
    before = datetime.now(timezone.utc)
    raw = news.capture_news(TICKER, DAY, URL, transport=replay(response()))
    after = datetime.now(timezone.utc)
    acquired = json.loads(raw)["articles"][0]["acquired"]["value"]
    assert before <= datetime.fromisoformat(acquired) <= after


def test_concurrent_exports_keep_only_the_complete_candidate(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    start = Barrier(4)
    raw = response()

    def publish():
        start.wait(timeout=5)
        try:
            return export(tmp_path, raw)
        except FileExistsError:
            return None

    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(publish) for _ in range(4)]
        pins = [pin for future in futures if (pin := future.result()) is not None]
    expected = capture(raw)
    assert pins == [sha256(expected).hexdigest()]
    folder = tmp_path / ".myagentsearch" / "captures"
    assert list(folder.iterdir()) == [folder / (pins[0] + ".json")]
    assert (folder / (pins[0] + ".json")).read_bytes() == expected


def test_write_failure_cleans_owned_stage_and_permits_retry(tmp_path, monkeypatch):
    import stat

    fsync = os.fsync

    def fail_regular_file(fd):
        if stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError("synthetic file flush failure")
        fsync(fd)

    with monkeypatch.context() as patch:
        patch.setattr(os, "fsync", fail_regular_file)
        with pytest.raises(OSError, match="synthetic file flush failure"):
            export(tmp_path, response())
    folder = tmp_path / ".myagentsearch" / "captures"
    assert not list(folder.iterdir())
    pin = export(tmp_path, response())
    assert (folder / (pin + ".json")).read_bytes() == capture(response())


def test_preexisting_stage_is_never_consumed_or_removed(tmp_path):
    raw = response()
    folder = tmp_path / ".myagentsearch" / "captures"
    folder.mkdir(parents=True)
    other_stage = folder / (sha256(capture(raw)).hexdigest() + ".json.tmp")
    other_stage.write_bytes(b"other synthetic writer")
    with pytest.raises(FileExistsError):
        export(tmp_path, raw)
    assert list(folder.iterdir()) == [other_stage]
    assert other_stage.read_bytes() == b"other synthetic writer"


def test_review_tree_cannot_be_selected_as_a_root(tmp_path):
    root = tmp_path / ".myagentsearch-reviews" / "nested"
    root.mkdir(parents=True)
    with pytest.raises(ValueError):
        export(root, response())
    assert not list(root.iterdir())


def test_linked_captures_directory_refused(tmp_path, make_symlink):
    root = tmp_path / "root"
    exchange = root / ".myagentsearch"
    exchange.mkdir(parents=True)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    if os.name == "nt":
        # Windows junctions exercise the same reparse guard without symlink privileges.
        import _winapi

        _winapi.CreateJunction(str(elsewhere), str(exchange / "captures"))
    else:
        make_symlink(exchange / "captures", elsewhere, target_is_directory=True)
    with pytest.raises((ValueError, OSError)):
        export(root, response())
    assert not list(elsewhere.iterdir())
