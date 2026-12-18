# Architecture

Veritas is a read-only evidence layer, not a model, blockchain, or transaction signer.

```mermaid
flowchart LR
  Agent[Hermes Agent] --> Native[Native plugin]
  User[Direct slash command] --> Native
  Client[MCP client] --> MCP[MCP stdio server]
  Native --> Core[Evidence verifier]
  MCP --> Core
  Core --> RPC1[Robinhood RPC]
  Core --> RPC2[PublicNode RPC]
  Core --> Report[Deterministic evidence report]
```

## Observation pipeline

1. Validate the input hash and supported network.
2. Query each configured provider in parallel.
3. Confirm chain ID, receipt hash, reported block membership and transaction/receipt agreement.
4. Compare applicable observations without selecting conflicting status or value as fact.
5. Return an explicit evidence verdict, exact decimal wei amount, and limitations.
6. Hash the complete report for content identification. This digest is not a signature.

## Trust boundaries

- No private key, signing method, or transaction submission.
- RPC providers can be unavailable or share infrastructure; reported canonical membership is not a cryptographic proof.
- A receipt status does not establish finality, bridge delivery, token delivery, or reasons for failure.
- Natural language is a separate presentation layer. Use the deterministic report or `/txevidence` for exact values.
- Native default chain: Robinhood. MCP/core default: Ethereum for compatibility. Pass the chain explicitly.
