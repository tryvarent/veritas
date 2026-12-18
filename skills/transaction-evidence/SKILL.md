---
name: transaction-evidence
description: Evaluate a transaction evidence report and distinguish corroborated state from missing evidence.
---
Use verify_onchain_transaction for transaction hashes on Robinhood Chain, Ethereum, Base or HyperEVM; specify the chain. Explain the evidence verdict separately from receipt status. Report contradictory or unavailable observations. Do not infer failure cause, finality, bridge destination delivery, or wallet safety from a receipt alone. Never request private keys. Explain that the report SHA-256 identifies content, not authenticity.

When reporting, reproduce the deterministic display_report before adding analysis. Never omit requested receipt status, native value in wei, provider verdict, or finality limitation. If evidence disagrees, state that status and value are undetermined.
