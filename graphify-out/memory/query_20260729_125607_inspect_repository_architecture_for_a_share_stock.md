---
type: "query"
date: "2026-07-29T12:56:07.378968+00:00"
question: "Inspect repository architecture for A-share stock-card CLI, channels, Xueqiu, config, tests, skills, and output style"
contributor: "graphify"
outcome: "useful"
source_nodes: ["cli.py", "Channel", "XueqiuChannel", "Config", "AgentReach"]
---

# Q: Inspect repository architecture for A-share stock-card CLI, channels, Xueqiu, config, tests, skills, and output style

## Answer

Expanded from original query via graph vocab: [cli, command, registration, output, style, channel, xueqiu, config, test, skill, stock, provider]. Source verification found argparse registration and if/elif dispatch centralized in cli.py; Channel is a doctor-facing URL and backend-health contract; XueqiuChannel directly exposes quote/search/global-hot-post/hot-stock helpers but AgentReach core and CLI do not route them; Config is YAML with read-only and secure atomic writes; doctor alone has Rich plus JSON output while other handlers print ad hoc; current skill has a finance trigger but no finance command group or reference. A stock-card runtime therefore changes the documented installer-doctor-config product boundary and should be explicitly approved and isolated behind a service.

## Outcome

- Signal: useful

## Source Nodes

- cli.py
- Channel
- XueqiuChannel
- Config
- AgentReach