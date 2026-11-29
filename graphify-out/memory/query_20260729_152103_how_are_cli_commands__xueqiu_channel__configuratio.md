---
type: "query"
date: "2026-07-29T15:21:03.254756+00:00"
question: "How are CLI commands, Xueqiu channel, configuration, and tests structured for the Phase 1 stock-card vertical slice?"
contributor: "graphify"
outcome: "useful"
source_nodes: ["main()", "XueqiuChannel", "Config", "TestCLI"]
---

# Q: How are CLI commands, Xueqiu channel, configuration, and tests structured for the Phase 1 stock-card vertical slice?

## Answer

Expanded from graph vocabulary: cli, command, xueqiu, channel, config, pytest, quote, stock, tests, main, provider. The existing CLI registers and dispatches commands inside main(), while tests patch argv and capture stdout/stderr/SystemExit. XueqiuChannel owns channel health and low-level urllib quote collection with a module cookie jar and fixed timeout; it currently returns an unversioned dict and its tests stub the HTTP helper. Config supports read-only credential access and suite fixtures isolate HOME and the Xueqiu cookie jar. Phase 1 therefore needs a thin CLI entry and an independent stock_research service/adapter boundary rather than extending Channel business responsibilities.

## Outcome

- Signal: useful

## Source Nodes

- main()
- XueqiuChannel
- Config
- TestCLI