# On-chain Evidence — technical prototype (0.8.1)

An independent read-only multi-chain EVM receipt corroboration prototype for Hermes Agent and MCP. Not affiliated with Nous Research. Not a production release.

## Run and test
```sh
python -m unittest -v
python -m pip install -r requirements.txt
python mcp_server.py
```

Configure a local MCP server in Hermes `~/.hermes/config.yaml`:
```yaml
mcp_servers:
  onchain-evidence:
    command: python
    args: ["/absolute/path/onchain-evidence/mcp_server.py"]
```
Use the Python interpreter with the MCP dependency installed.

An experimental native Hermes plugin entry point and manifest are included. Copy this directory under ~/.hermes/plugins/onchain-evidence and enable with `hermes plugins enable onchain-evidence`. Run Hermes plugin doctor before use. The bundle passed Plugin Doctor and native registry dispatch on an official Hermes source checkout; a complete UI/LLM session remains untested. The native plugin registers its bundled skill; it can also be copied manually for MCP-only use.

## Verification status
- 14 unit tests passed with simulated RPC responses.
- MCP SDK stdio handshake, tool discovery and invalid input rejection passed.
- Live agreement observed across PublicNode, dRPC and Alchemy for transaction 0xca2bbc0b386e85853e8a49f53485e1491d5c278484b4ca084798785e2ce4f322 at block 26653081. LlamaNodes failed; excluded from defaults. Native Hermes registration and registry dispatch have now passed against the official source checkout. A full LLM-driven conversation has not been tested.
- Robinhood mainnet is the primary product target. Ethereum, Base and HyperEVM remain supported. Explicitly specify chain="robinhood"; the legacy default remains Ethereum for backwards compatibility. Does not determine finality, bridge delivery or cause of transaction failure. No private keys or transaction signing.
- Report digest identifies report content, not on-chain inclusion or provider authenticity.

## References
- https://hermesagent.com/docs/developer-guide/plugins
- https://hermesagent.com/docs/user-guide/features/mcp
- https://ethereum.org/developers/docs/apis/json-rpc/
- https://ethereum.publicnode.com/
- https://drpc.org/docs/ethereum-api
- https://www.alchemy.com/rpc/ethereum

Next: handle public provider rate limits, add bridge-specific adapters and validate native plugin on Hermes.

### MCP live test
An MCP SDK client invoked the tool over stdio with the host's required network proxy and certificate configuration. All three default providers agreed on the receipt and reported block membership (block 26653081). Without the network configuration in this restricted environment, all providers correctly returned unavailable. On hosts requiring a proxy, pass the host's network environment to the MCP subprocess using the supported client configuration. Never embed proxy credentials in a public repository.

### Native Hermes runtime test
- Official repository commit: 9bf295f6d8cab2ca3a6e1cc731b4992a7d715a10.
- Plugin Doctor: registered verify_onchain_transaction; zero findings after declaring provides_tools.
- Real Hermes PluginManager discovery and tools.registry.dispatch: passed with provider_agreement on live Ethereum transaction, block 26653081, gas 148531.
- Several unrelated bundled plugins failed to load in the lean test environment because requests was absent. This did not prevent our plugin from registering or returning real data.
- No LLM provider, keys or chat session configured. No official catalog submission.

### Multi-chain additions
- Explicit chain selection and chain-ID validation for Ethereum (1), Base (8453), HyperEVM (999).
- Pending transaction observation is distinguished from absent data. Neither pending nor absent implies that a transfer failed.
- Source and destination receipts can be checked separately. Protocol-specific message correlation is not implemented; two successful receipts alone do not establish a bridge delivery.
- Sources: https://docs.base.org/base-chain/api-reference/ethereum-json-rpc-api/eth_chainId and https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/hyperevm.

Live checks (v0.4):
- Base: 0x6774c1892880fde08949db589567dc5e6f8dd8bafc228e1efa7497be18664511, block 71785391, two providers agreed.
- HyperEVM: 0x618df9c32b81becf6b95c0e49edd9d97bab96a3ee08d99ad248dbd10d387e0f9, block 54178455, official RPC observed the receipt; second provider returned HTTP error. Verdict single_provider_only.
- All 9 tests and the real Hermes Plugin Doctor passed. Multi-chain live reads tested directly against the core; prior native and MCP live dispatch tests were Ethereum. See v0.6 guided conversation test below.

### Robinhood Chain priority (v0.5)
- Mainnet chain ID 4663; official RPC https://rpc.mainnet.chain.robinhood.com and second RPC https://robinhood-rpc.publicnode.com.
- Official docs: https://docs.robinhood.com/chain/connecting/
- Live receipt corroboration passed in both the direct verifier and the actual Hermes tool registry. Transaction 0xb27e88d864fa5d6e9a943b4a2adc6071c63fcd0d15c1e6058cc29183204dc597, block 140666551, both providers reported successful receipt and identical block hash. This sample's gasUsed is 0 as returned by both providers; it is not a claim that all Robinhood transactions cost zero.
- Plugin Doctor passed; all 14 unit tests passed. Bridge message matching, deployment and catalog review remain untested/not performed; see v0.6 conversation test.

### v0.6 guided AI conversation test
- One complete guided English prompt through actual Hermes AIAgent with local Qwen3.5-0.8B and llama.cpp; no cloud model API key.
- Model independently emitted one tool call using the requested chain, received matching live Robinhood receipts, and answered with corresponding status, block number, and qualification.
- See e2e_test_report.json for the actual public prompt, tool call, evidence and final response (no hidden reasoning).
- A model of this size is not recommended as a production reliability benchmark. Its phrasing 'accepted by providers' is imprecise: providers reported the same receipt.
- Model files/runtime are not bundled. A configured compatible model provider is required for Hermes conversations.

### v0.7 technical hardening
- Validates chain, transaction hash, receipt, canonical block membership, matching transaction block and sender/recipient.
- Corroborates requested native-asset value as an exact decimal wei string; value is not proof of token delivery.
- Rejects duplicate exact RPC URLs, non-read methods and oversized or malformed responses. Distinct provider endpoints can still share underlying infrastructure.
- 14 unit tests passed, including mismatched block, conflicting value, duplicate URL and integer precision.
- Two live Robinhood providers agreed on the expanded evidence report for the previous sample (native value 0). A sampled latest block contained no nonzero native-value candidate; nonzero amount precision tested with fixtures, not yet live.
- Current Plugin Doctor passed. The bundled v0.6 end-to-end report is a historical test of that prior build, not a claim that v0.7's model conversation was retested.

### v0.7.1 additional validation
- Live nonzero-value test on Robinhood block 140679486: two providers agreed on 49322582864000 wei, successful receipt, common sender/recipient and gas used 21000.
- Repeated full Hermes AI conversation with no explicit function name in prompt. The small Qwen model selected the correct native tool, got consistent live evidence, and reproduced the exact value. It omitted the requested transaction status from its final sentence, so the answer-completeness criterion is partial, not passed.
- See e2e_nonzero_test_report.json for sanitized test evidence. No functional code changes from v0.7 except version metadata.

### v0.8 deterministic reporting
- Adds top-level summary and server-produced display_report with receipt status, native wei value, provider verdict, observed count and finality limitation.
- If providers disagree, the summary does not choose a conflicting status/value.
- 16 unit tests passed, current Plugin Doctor passed, live Robinhood test reproduced status success and value 49322582864000 wei across two sources.
- The previous model tests remain historical. A post-v0.8 model conversation has not been run; backend summary can be rendered directly without relying on the model to verbalize every field.

### v0.8.1 retest of v0.8 conversation
- The actual Hermes Agent with local Qwen3.5 selected the proper tool and both Robinhood providers agreed; the structured backend report contained success and exact wei value.
- Final model prose again gave only the wei amount, omitting status. Backend reporting passed; unguided answer completeness remains partial. A product UI should render the deterministic evidence report directly. No new functional code changes.

### V0.9 compact native tool response
Native Hermes tool defaults to Robinhood and summary detail; request `detail: full` for complete provider observations. MCP retains its previous full-report interface. The compact response puts deterministic status, value, agreement and finality first. Full observations are generated per call, not persistently stored; requesting full detail performs a fresh query. Local fixture tests only in this revision; live RPC and full Hermes conversation regression tests remain pending.

### v0.9.1 — direct exact evidence
Added the native Hermes in-session slash command /txevidence, with a verified real dispatcher live call. v0.9 natural language regression selected the correct tool but final model prose was wrong: 100x wei overstatement and missing receipt status. The v0.9.1 deterministic command does not depend on that prose. See README and verification results.
