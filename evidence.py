"""Read-only transaction evidence. Agreement is not a cryptographic proof."""
import concurrent.futures
import json
import re
import urllib.request
import hashlib

PROVIDERS = {
    "publicnode": "https://ethereum-rpc.publicnode.com",
    "drpc": "https://eth.drpc.org/",
    "alchemy": "https://eth-mainnet.g.alchemy.com/public",
}
CHAINS = {
    "robinhood": (4663, {"robinhood":"https://rpc.mainnet.chain.robinhood.com", "publicnode":"https://robinhood-rpc.publicnode.com"}),
    "ethereum": (1, PROVIDERS),
    "base": (8453, {"publicnode":"https://base-rpc.publicnode.com", "base":"https://mainnet.base.org"}),
    "hyperevm": (999, {"hyperliquid":"https://rpc.hyperliquid.xyz/evm", "onfinality":"https://hyperliquid.api.onfinality.io/evm/public"}),
}
HASH = re.compile(r"0x[0-9a-fA-F]{64}\Z")
ADDRESS = re.compile(r"0x[0-9a-fA-F]{40}\Z")
QUANTITY = re.compile(r"0x(?:0|[1-9a-fA-F][0-9a-fA-F]*)\Z")
READ_METHODS = frozenset({"eth_chainId", "eth_getTransactionReceipt", "eth_getTransactionByHash", "eth_getBlockByNumber"})
def quantity(value):
    if not isinstance(value,str) or not QUANTITY.fullmatch(value):
        raise ValueError("Invalid RPC quantity")
    return int(value,16)
def address(value, nullable=False):
    if value is None and nullable:
        return None
    if not isinstance(value,str) or not ADDRESS.fullmatch(value):
        raise ValueError("Invalid address")
    return value.lower()


def rpc(url, method, params):
    if method not in READ_METHODS: raise ValueError("RPC method not allowed")
    req = urllib.request.Request(url, data=json.dumps({"jsonrpc":"2.0","id":1,"method":method,"params":params}).encode(), headers={"Content-Type":"application/json","User-Agent":"onchain-evidence/0.1"})
    with urllib.request.urlopen(req, timeout=8) as response:
        raw = response.read(4_000_001)
        if len(raw)>4_000_000: raise ValueError("RPC response exceeds limit")
        body = json.loads(raw)
    if not isinstance(body,dict) or body.get("jsonrpc") != "2.0" or body.get("id") != 1 or "error" in body or "result" not in body:
        raise ValueError("RPC returned an error or invalid response")
    return body["result"]

def observe(name, url, tx_hash, call, chain_id):
    try:
        if quantity(call(url, "eth_chainId", [])) != chain_id:
            raise ValueError("Unexpected chain ID")
        r = call(url, "eth_getTransactionReceipt", [tx_hash])
        if r is None:
            tx = call(url, "eth_getTransactionByHash", [tx_hash])
            if isinstance(tx,dict) and tx.get("hash","").lower()==tx_hash and tx.get("blockHash") is None:
                return {"provider":name,"state":"pending"}
            return {"provider":name,"state":"not_observed"}
        if r["transactionHash"].lower() != tx_hash:
            raise ValueError("Receipt hash mismatch")
        b = call(url, "eth_getBlockByNumber", [r["blockNumber"], False])
        if not b or b["hash"].lower() != r["blockHash"].lower() or tx_hash not in [h.lower() for h in b["transactions"]]:
            raise ValueError("Receipt not in reported canonical block")
        tx = call(url, "eth_getTransactionByHash", [tx_hash])
        if not isinstance(tx,dict) or tx.get("hash","").lower()!=tx_hash:
            raise ValueError("Transaction hash mismatch")
        if tx.get("blockHash","").lower()!=r["blockHash"].lower() or quantity(tx["blockNumber"])!=quantity(r["blockNumber"]):
            raise ValueError("Transaction and receipt block mismatch")
        src=address(tx["from"]); dst=address(tx.get("to"), nullable=True)
        if address(r["from"])!=src or address(r.get("to"),nullable=True)!=dst:
            raise ValueError("Receipt and transaction address mismatch")
        s = quantity(r["status"])
        if s not in (0,1): raise ValueError("Invalid receipt status")
        evidence = {"chain_id":chain_id,"transaction_hash":tx_hash,"block_number":quantity(r["blockNumber"]),"block_hash":r["blockHash"].lower(),"status":"success" if s else "failed","gas_used":quantity(r["gasUsed"]),"from":src,"to":dst,"transaction_value_wei":str(quantity(tx["value"]))}

        return {"provider":name,"state":"observed","evidence":evidence}
    except Exception as exc:
        return {"provider":name,"state":"unavailable","error":type(exc).__name__}

def verify_transaction(tx_hash, chain="ethereum", *, call=rpc, providers=None):
    if not isinstance(tx_hash,str) or not HASH.fullmatch(tx_hash):
        raise ValueError("Expected a 32-byte hex transaction hash")
    tx_hash = tx_hash.lower()
    if chain not in CHAINS:
        raise ValueError("Unsupported chain")
    chain_id, default_providers = CHAINS[chain]
    providers = default_providers if providers is None else providers
    if len(set(providers.values())) != len(providers):
        raise ValueError("Duplicate RPC endpoint")
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,len(providers))) as pool:
        observations = list(pool.map(lambda p: observe(*p, tx_hash, call, chain_id), providers.items()))
    valid = [o["evidence"] for o in observations if o["state"]=="observed"]
    if not valid:
        states = {o["state"] for o in observations}
        verdict = "pending_observed" if "pending" in states else ("not_observed" if states == {"not_observed"} else "insufficient_evidence")
    elif any(e != valid[0] for e in valid) or any(o["state"]=="pending" for o in observations):
        verdict = "provider_disagreement"
    elif len(valid)>=2:
        verdict = "provider_agreement"
    else:
        verdict = "single_provider_only"
    report = {"transaction_hash":tx_hash,"chain":chain,"chain_id":chain_id,"verdict":verdict,"observations":observations,"limitations":["RPC agreement is corroboration, not cryptographic proof.","A failed receipt does not reveal the failure cause.","A successful source transaction does not establish bridge delivery.","Finality is not evaluated in this prototype.","Transaction value is the requested native-asset value, not proof of token delivery.","RPC providers may share underlying infrastructure."]}
    # Deterministic summary: never select one conflicting receipt as fact.
    agreed = valid[0] if verdict in ("provider_agreement","single_provider_only") else None
    summary = {
        "verdict": verdict,
        "observed_receipts": len(valid),
        "total_providers": len(observations),
        "receipt_status": agreed["status"] if agreed else None,
        "transaction_value_wei": agreed["transaction_value_wei"] if agreed else None,
        "block_number": agreed["block_number"] if agreed else None,
        "finality": "not_evaluated",
    }
    report["summary"] = summary
    report["display_report"] = (
        f"Receipt status: {summary['receipt_status'] or 'undetermined'} | "
        f"Native transaction value: {summary['transaction_value_wei'] if agreed else 'undetermined'} wei | "
        f"Provider verdict: {verdict} | Receipts observed: {len(valid)}/{len(observations)} | Finality: not evaluated."
    )
    report["report_sha256"] = hashlib.sha256(json.dumps(report,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    return report


def format_agent_report(report, detail="summary"):
    """Keep mandatory evidence first; full observations remain available on request."""
    if detail == "full":
        return report
    if detail != "summary":
        raise ValueError("Unsupported detail level")
    return {"display_report": report["display_report"], "chain": report["chain"],
            "transaction_hash": report["transaction_hash"], "summary": report["summary"],
            "limitations": report["limitations"], "report_sha256": report["report_sha256"]}
