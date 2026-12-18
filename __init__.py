import json
from pathlib import Path
from .evidence import verify_transaction, format_agent_report, CHAINS, HASH
SCHEMA = {
    "name":"verify_onchain_transaction",
    "description":"Corroborate a supported EVM transaction receipt and block membership using multiple public RPC providers. Always report receipt status, native value, provider verdict and finality from display_report. Read-only. Does not prove bridge settlement or finality.",
    "parameters":{"type":"object","properties":{"chain":{"type":"string","enum":["robinhood","ethereum","base","hyperevm"],"default":"robinhood"},"detail":{"type":"string","enum":["summary","full"],"default":"summary"},"tx_hash":{"type":"string","description":"supported EVM transaction hash"}},"required":["tx_hash"],"additionalProperties":False}
}
def handle(args, **kwargs):
    try:
        return json.dumps(format_agent_report(verify_transaction(args["tx_hash"],args.get("chain","robinhood")), args.get("detail","summary")))
    except Exception as exc:
        return json.dumps({"error":type(exc).__name__})
def direct_evidence(raw_args: str) -> str:
    """Return the backend's exact evidence report, without a model rewrite."""
    usage = "Usage: /txevidence <transaction_hash> [robinhood|ethereum|base|hyperevm]"
    parts = raw_args.split()
    if not 1 <= len(parts) <= 2 or not HASH.fullmatch(parts[0]):
        return usage
    chain = parts[1].lower() if len(parts) == 2 else "robinhood"
    if chain not in CHAINS:
        return usage
    try:
        report = verify_transaction(parts[0], chain)
    except Exception:
        return "Evidence query failed. No transaction status or value established."
    return (
        f"Chain: {report['chain']} (chain ID {report['chain_id']})\n"
        f"Transaction: {report['transaction_hash']}\n"
        f"{report['display_report']}\n"
        "RPC agreement is corroboration, not cryptographic proof. Native value is requested value, not proof of token delivery.\n"
        f"Report SHA-256 (content identifier): {report['report_sha256']}"
    )

def register(ctx):
    ctx.register_tool(name=SCHEMA["name"], toolset="onchain_evidence", schema=SCHEMA, handler=handle)
    ctx.register_skill("transaction-evidence", Path(__file__).parent / "skills" / "transaction-evidence" / "SKILL.md")

    ctx.register_command("txevidence", handler=direct_evidence, description="Show a read-only transaction evidence report without an AI rewrite", args_hint="<transaction_hash> [chain]")
