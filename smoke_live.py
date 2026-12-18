"""Run a fresh, read-only Robinhood smoke test; no model API key required."""
import json
from evidence import verify_transaction

HASH = "0x5ecd1bf04295e885f9b18b8dbaf8050dfc7cad6a81f62d5a56d1b4cf6759dfa4"
if __name__ == "__main__":
    result = verify_transaction(HASH, "robinhood")
    print(json.dumps(result, indent=2))
    s = result["summary"]
    passed = (
        s["verdict"] == "provider_agreement"
        and s["observed_receipts"] == s["total_providers"] == 2
        and s["receipt_status"] == "success"
        and s["transaction_value_wei"] == "49322582864000"
        and s["finality"] == "not_evaluated"
    )
    raise SystemExit(0 if passed else 1)
