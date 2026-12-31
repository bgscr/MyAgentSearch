# Offline Stockstar Reader candidate export

`agent_reach.media_capture.capture_news(ticker, session, url, *, transport, clock=...)` returns UTF-8 JSON bytes for one unreviewed media candidate. `export_news(root, ticker, session, url, *, transport, clock=...)` publishes those bytes under the existing private report root at `.myagentsearch/captures/<sha256>.json` and returns their SHA-256. Publication is exclusive. A repeated digest raises `FileExistsError` and preserves the original bytes. Windows flushes the file before renaming it. Directory-entry durability across power loss depends on the filesystem.

Both functions require an injected **offline** transport. Its signature is `transport(request, *, timeout, max_bytes) -> bytes`. It receives the same plain-text Jina GET request built for `WebChannel.read`. The replay must finish within three seconds and return at most 65,536 original response bytes. The exporter makes one call. It checks the byte limit and elapsed time after return and checks the deadline before returning a candidate. The callable must enforce the bounds while reading. There is no production transport, fallback or capture CLI.

The source scope is one caller-selected `https://stock.stockstar.com/RB<YYYYMMDD><8 digits>.shtml` for `600895.SH`. The selected session must match the URL date. The supported plain-text envelope has a title, the exact `URL Source`, an optional Reader `Published Time` header, and one `Markdown Content` section. The section may repeat the title, followed by exactly one page byline and one complete dispatch sentence. The accepted layout can be replayed with this **invented offline page**.

```text
Title: 合成测试稿

URL Source: https://stock.stockstar.com/RB2024022900000001.shtml

Markdown Content:
合成测试稿

2024-02-29 09:32:00 来源：证券之星

09点31分张江高科（600895）触及涨停板。
```

The page byline supplies the civil publication time and publisher. The exporter interprets that time in Asia/Shanghai. A Reader header, date-only byline, recommendation, unsupported layout or ambiguous body cannot establish a qualified dispatch. The qualified sentence must describe the selected security and an event no later than the same-session publication, with publication at or before 15:00. A prefix in the form `证券之星2月29日盘中消息，` must agree with the session.

The exporter samples its clock once **after** the transport returns. The default is the current UTC instant. An injected aware datetime is intended for deterministic tests and preserves its offset and microseconds. Acquisition must be at or after publication. Reading an old page today therefore records today's acquisition. Replays supply no proof that anyone held the source at the historical decision time.

The `personal-analysis-news-capture.v2` packet binds the exact raw response bytes by SHA-256. `reader_revision` and `exporter_sha256` identify the LF-normalized source bytes of `agent_reach/channels/web.py` and `agent_reach/media_capture.py`. It contains one article with the original URL, publisher, security, kind, page publication time and zone, acquisition instant, qualifying sentence and its UTF-8 SHA-256. An independent reviewer must verify the source and separately bind any review to the candidate. No live layout, historical acquisition or origin authenticity has been verified by these synthetic tests.

Run `python -B -m pytest -q -p no:cacheprovider tests/test_media_capture.py tests/test_announcement_export.py` in the producer worktree with its project interpreter.
