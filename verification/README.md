# Verification records

These are recorded prototype tests from 2026-12-18, not newly generated chain
snapshots on every repository view.

- `live-robinhood.json`: v0.9 direct live RPC observations.
- `live-mcp.json`: v0.9 MCP stdio live invocation.
- `hermes-conversation-v09.json`: tool selection passed; model's final answer failed.
- `hermes-slash-live.json`: native v0.9.1 dispatcher and exact deterministic output.
- `unit-tests.txt`: 26 offline fixture tests on the engine and adapter.
- `history/`: earlier model-turn experiments. Not current accuracy guarantees.

The public transaction hash used for smoke testing is a historical sample.
Run `python -m unittest discover -v` for deterministic local tests or
`python smoke_live.py` for a fresh live read. Live tests are not a CI prerequisite.
