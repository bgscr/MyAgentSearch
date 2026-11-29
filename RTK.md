# RTK - Rust Token Killer (Codex CLI)

This project uses the OSS edition of RTK as a token-optimized CLI proxy.
The Windows development environment was verified with [RTK v1.2.1](https://github.com/rtk-ai/rtk/releases/tag/v1.2.1).

## Rule

Always prefix shell commands with `rtk`.

Examples:

```bash
rtk git status
rtk cargo test
rtk npm run build
rtk pytest -q
```

## Meta Commands

```bash
rtk gain            # Token savings analytics
rtk gain --history  # Recent command savings history
rtk proxy <cmd>     # Run raw command without filtering
```

## Verification

```bash
rtk --version
rtk gain
rtk git rev-parse --show-toplevel
```
