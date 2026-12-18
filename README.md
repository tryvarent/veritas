<div align="center">
  <img src="assets/varent-logo.webp" width="112" alt="Varent" />
  <h1>Veritas</h1>
  <p><strong>Evidence Before Intelligence.</strong></p>
  <p>On-chain evidence infrastructure by Varent.</p>
  <p><a href="https://tryvarent.tech">Website</a> · <a href="https://x.com/TryVarent">X / @TryVarent</a> · <a href="docs/ARCHITECTURE.md">Architecture</a></p>
  <p>Technical preview v0.9.1 · Robinhood-first · Native Hermes + MCP · Read-only</p>
</div>

Veritas gives AI agents access to corroborated on-chain transaction evidence.
Rather than asking a model to infer a transaction's state, it retrieves and
cross-checks receipts through public RPC endpoints and returns a deterministic report.
Veritas is an independent third-party project and is not affiliated with Robinhood or Nous Research.

## What it does

- Cross-checks transaction receipts, reported block membership, sender, recipient,
  requested native value (exact wei string), status and gas used across RPC endpoints.
- Returns a deterministic summary with the evidence verdict and explicit limits.
- Supports Robinhood (4663), Ethereum (1), Base (8453) and HyperEVM (999).
- Uses public RPCs and never requests a wallet key or signs transactions.

RPC agreement is corroboration, not cryptographic inclusion or finality proof.
A successful source receipt does not prove bridge delivery, token delivery,
wallet safety or correct execution of an intended trade. RPC endpoints may share
underlying infrastructure. For pending or missing receipts, do not infer failure.

## Install as a native Hermes plugin

1. Use a Hermes installation with a configured compatible model provider.
2. Clone into the active Hermes profile's plugin directory. For the default profile:
   ```sh
   git clone https://github.com/tryvarent/veritas.git ~/.hermes/plugins/onchain-evidence
   ```
   The internal plugin name remains `onchain-evidence` to preserve the tested interface.
3. Check and enable it:
   ```sh
   hermes plugins doctor onchain-evidence
   hermes plugins enable onchain-evidence
   ```
4. Start a new Hermes conversation. Example:
   > Check transaction 0x5ecd1bf04295e885f9b18b8dbaf8050dfc7cad6a81f62d5a56d1b4cf6759dfa4 on Robinhood. Report the receipt status, exact wei value and provider agreement.

The native tool defaults to Robinhood and compact detail. Specify the chain
when investigating another network. Request `detail: full` for the current
complete observations. This is a new query, not a saved history of a previous
report. The full report hash identifies content and is not a signature.

## Exact evidence without a model rewrite

For a deterministic result in a Hermes session, type:

```
/txevidence 0x5ecd1bf04295e885f9b18b8dbaf8050dfc7cad6a81f62d5a56d1b4cf6759dfa4
```

Optionally append a supported chain name. The slash command defaults to Robinhood.
It calls the same read-only verifier and returns status, exact native wei value,
provider verdict, count, finality limitation, and the report content identifier
directly. No model generates the command's response.
Registration and direct invocation through Hermes' real slash-command dispatcher
were tested; individual Hermes UI and messaging surfaces were not tested.

## MCP alternative

Install dependencies into a separate Python environment:
```sh
python -m pip install -r requirements.txt
```

Add a server under `mcp_servers` in your active Hermes config:
```yaml
mcp_servers:
  onchain-evidence:
    command: /absolute/path/to/python
    args: ["/absolute/path/to/onchain-evidence/mcp_server.py"]
```

Or use any MCP client with stdio support. The MCP tool returns full evidence.
For legacy compatibility the MCP default is Ethereum; pass `chain: robinhood`
explicitly. Choose native OR MCP integration to avoid duplicate tools.

## Validate

```sh
python -m unittest discover -v
python smoke_live.py
```

The first command uses deterministic fixtures, including native plugin adapter
tests. The second uses real public Robinhood RPC endpoints. Its known historical
sample is expected to have status success and value 49322582864000 wei with two
matching observations. Network outages, rate limits, or unavailable history can
cause the live check to fail; such a failure is not evidence of transaction loss.

## Verification — 2026-12-18

| Check | Result |
|---|---|
| Unit tests | 26/26 passed |
| v0.9.1 Hermes Plugin Doctor | Passed, zero findings |
| v0.9 direct Robinhood live lookup | 2/2 providers agreed |
| v0.9 MCP stdio live lookup | 2/2 providers agreed |
| v0.9 Hermes natural-language tool selection | Passed |
| v0.9 model final prose | Failed: omitted status and inflated exact wei value 100x |
| v0.9.1 direct Hermes slash command | Passed: exact status and value, 2/2 sources |

Hermes source checkout: `9bf295f6d8cab2ca3a6e1cc731b4992a7d715a10`.
Local test model: Qwen3.5-0.8B-Q4_0 via llama.cpp b13435.
No paid model API was used. The v0.9.1 slash-command output does not
establish that natural-language accuracy is fixed. A better compatible model
and broader prompt evaluation remain release requirements.

## Evidence and limitations

See `verification/` for the latest reproducible test results, and
`docs/DEVELOPMENT_HISTORY.md` for historical prototype notes. Earlier model test reports
in `verification/history/` are historical and are not evidence of current model accuracy.

A consumer interface should render `display_report` or the typed `summary`
directly. A small language model may omit or misstate individual fields.
The verified tool output remains separate from AI prose.

Not a production SLA, security audit, marketplace approval, hosted service,
or guarantee for every model/prompt. Bridge message matching and finality checks
are not implemented. Public RPC availability is not guaranteed.

## Repository structure

```
evidence.py                     # Read-only multi-provider verifier
__init__.py                     # Native Hermes adapter and /txevidence
mcp_server.py                   # MCP stdio adapter
skills/transaction-evidence/    # Agent usage guidance
test_evidence.py                # Verifier and report fixtures
test_native_adapter.py          # Native handler and slash command tests
smoke_live.py                   # Real RPC opt-in smoke test
verification/                   # Recorded test evidence
docs/                           # Architecture and development history
```

## Roadmap

- Improve evaluation of natural-language answers, especially numeric fidelity.
- Build a browser interface that renders deterministic evidence directly.
- Add protocol-aware evidence adapters and broader failure coverage.
- Prepare a catalogue submission once review requirements are satisfied.

Catalogue inclusion, hosting, and website availability are not asserted here.

## Reference

Hermes plugin documentation: https://hermesagent.com/docs/developer-guide/plugins
MCP docs: https://hermesagent.com/docs/user-guide/features/mcp
Robinhood Chain: https://docs.robinhood.com/chain/connecting/
