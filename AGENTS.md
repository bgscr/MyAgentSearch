@RTK.md

@CLAUDE.md

## Shell

Use `pwsh` (PowerShell 7+) by default; use `powershell.exe` only when PowerShell 5.1 is required.

## Configuration and constants

- Never commit credentials. Read them through the project's approved credential mechanism and keep them out of logs, examples, and test fixtures. Use synthetic values in tests.
- Do not embed deployment-specific paths, endpoints, or operator-tunable defaults in business logic. Use the existing configuration layer with named, validated defaults and an explicit precedence. Keep fixtures local to tests; do not promote sample values to production defaults.
- Keep protocol versions, trust boundaries, security allowlists, and enforced budget ceilings as named policy constants in the owning module or contract. Do not make them operator-overridable just to remove a literal. Policy changes require positive and negative regression tests.
- Document intentionally limited pilots. When a policy spans repositories, keep the supported scope and versions explicit and test both sides before widening it. Do not generalize a pilot by accepting arbitrary inputs.

## graphify

This project has a knowledge graph at graphify-out/ with god nodes, community structure, and cross-file relationships.

When the user types `/graphify`, use the installed graphify skill or instructions before doing anything else.

Rules:
- For codebase questions, first run `graphify query "<question>"` when graphify-out/graph.json exists. Use `graphify path "<A>" "<B>"` for relationships and `graphify explain "<concept>"` for focused concepts. These return a scoped subgraph, usually much smaller than GRAPH_REPORT.md or raw grep output.
- Dirty graphify-out/ files are expected after hooks or incremental updates; dirty graph files are not a reason to skip graphify. Only skip graphify if the task is about stale or incorrect graph output, or the user explicitly says not to use it.
- If graphify-out/wiki/index.md exists, use it for broad navigation instead of raw source browsing.
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context.
- After modifying code, run `graphify update .` to keep the graph current (AST-only, no API cost).
