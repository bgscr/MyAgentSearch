# Offline announcement directory export

The `announcement-export` subcommand prepares one local candidate ticket for TradingAgents. It accepts one Shanghai A-share, one selected session and the exact Personal Full window from seven calendar days before that session at 00:00:00 through the selected close at 15:00:00 (UTC+08:00). The caller supplies the session from its own calendar. No live announcement endpoint has been qualified. The default transport is disabled.

In PowerShell 7 with the fork's dependencies already installed, use the existing project interpreter from the producer worktree. Set `$reportRoot` to an existing local test directory and `$fixture` to the full path of a synthetic JSON file.

```powershell
& $python -B -m agent_reach.cli announcement-export --ticker 600895.SH --session 2024-02-29 --start 2024-02-22T00:00:00+08:00 --cutoff 2024-02-29T15:00:00+08:00 --root $reportRoot --fixture $fixture --max-requests 1 --timeout-ms 4000
```

A fixture models an **invented offline directory response**. Its field names do not describe an SSE API. For example:

```json
{"contract":"synthetic-sse-directory.v1","outcome":"ok","rows":[{"ticker":"600895.SH","publisher":"issuer:600895.SH","document_id":"fixture-notice","version":"fixture-r1","url":"https://www.sse.com.cn/disclosure/notice/fixture.pdf","published_at":"2024-02-28T10:00:00+08:00"}]}
```

An `ok` response with an empty array represents a successful empty directory. A synthetic failure uses `timeout` or `unavailable` with an empty array. An admitted row needs an issuer or SSE publisher, document ID, version, exact HTTPS SSE disclosure locator and precise publication timestamp. The adapter discards foreign securities and out-of-window rows, merges identical locators and rejects malformed inputs and contradictory locators. Bounds are one logical read, 64 KiB, 64 input rows, 12 distinct candidates, and at most 4 seconds of discovery time with checks around the local read and classification. It performs zero external requests. Writing the terminal files is separate from the discovery deadline. An expired deadline prevents reading even a malformed fixture. Version tokens reject these case-insensitive placeholders: `current`, `head`, `latest`, `n-a`, `na`, `none`, `null`, `unavailable`, `undefined`, `unknown`, `unspecified`, `unversioned`. Other tokens still need independent evidence of an official immutable version.

The producer creates a fresh UUID-hex attempt per invocation. Files are published exclusively under `.myagentsearch/attempts/<attempt>/`. On success, `locators.json` binds the exact source-response SHA-256 and the admitted official-locator fields. Next, `result.json` binds its own attempt, the SHA-256 of that sidecar, outcome, normalized ticker/window, candidate IDs, source mode, zero external requests and adapter-module SHA-256 (UTF-8 source bytes with CRLF normalized to LF). The source fingerprint is an integration pin, not proof of origin. On failure the result has no candidates and a null locator digest. Stdout reports the attempt, status and SHA-256 of the exact terminal file. On POSIX, each directory name and each link and unlink is followed by a parent-directory fsync. The locator name is persisted before the result marker. On Windows each file is flushed before its atomic no-replace rename in the exclusive attempt directory. Persistence of directory entries across power loss depends on the Windows filesystem and storage. Always use the ticket from this invocation. Exit codes 0, 3 and 2 indicate success, published unsuccessful attempt, and argument/publication failure respectively.

Candidate ID v1 is lowercase SHA-256 over UTF-8 compact JSON of `["announcement-id.v1", canonical_ticker, original_publisher, document_id, official_version, original_url]` (no separator spaces or trailing newline). The consumer independently binds these fields to its separately reviewed original, whose digest is obtained from its reviewer. Locator metadata is a lead for review. It supplies no body, availability timestamp, observed timestamp, rating, or authorization. A real integration needs a documented official directory and permissions, independently archived version/timestamp/original evidence, a separately pinned producer/consumer pair, a reviewed physical network budget and an approved live validation. Synthetic versions, dates and hashes cannot stand in for those records.

Run `python -B -m pytest -q -p no:cacheprovider tests/test_announcement_export.py` to exercise the offline producer boundary.
