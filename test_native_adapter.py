"""Test the public native plugin handler contract without network."""
import importlib.util
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from test_evidence import H, P, fixture
from evidence import verify_transaction

path = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location(
    "onchain_evidence_native_test", path / "__init__.py",
    submodule_search_locations=[str(path)],
)
plugin = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = plugin
spec.loader.exec_module(plugin)

class NativeAdapterTests(unittest.TestCase):
    def setUp(self):
        def robinhood_fixture(url, method, params):
            if method == "eth_chainId":
                return "0x1237"
            return fixture(url, method, params)
        self.report = verify_transaction(H, "robinhood", call=robinhood_fixture, providers=P)

    def test_default_is_robinhood_compact(self):
        with patch.object(plugin, "verify_transaction", return_value=self.report) as call:
            result = json.loads(plugin.handle({"tx_hash": H}))
        call.assert_called_once_with(H, "robinhood")
        self.assertEqual(result["chain"], "robinhood")
        self.assertIn("Receipt status: success", result["display_report"])
        self.assertEqual(result["summary"]["transaction_value_wei"], "1")
        self.assertNotIn("observations", result)
        self.assertEqual(result["limitations"], self.report["limitations"])

    def test_full_report_keeps_observations(self):
        with patch.object(plugin, "verify_transaction", return_value=self.report):
            result = json.loads(plugin.handle({"tx_hash": H, "detail": "full"}))
        self.assertEqual(result, self.report)

    def test_explicit_chain_not_overridden(self):
        with patch.object(plugin, "verify_transaction", return_value=self.report) as call:
            plugin.handle({"tx_hash": H, "chain": "base"})
        call.assert_called_once_with(H, "base")

    def test_bad_input_not_reported_as_success(self):
        self.assertEqual(json.loads(plugin.handle({"tx_hash": "invalid"})), {"error": "ValueError"})

    def test_direct_command_default_exact_report(self):
        with patch.object(plugin, "verify_transaction", return_value=self.report) as call:
            text = plugin.direct_evidence(H)
        call.assert_called_once_with(H, "robinhood")
        self.assertIn(self.report["display_report"], text)
        self.assertIn(self.report["report_sha256"], text)
        self.assertIn("not cryptographic proof", text)

    def test_direct_command_explicit_chain(self):
        with patch.object(plugin, "verify_transaction", return_value=self.report) as call:
            plugin.direct_evidence(H + " ethereum")
        call.assert_called_once_with(H, "ethereum")

    def test_direct_command_invalid_input_no_rpc(self):
        with patch.object(plugin, "verify_transaction") as call:
            for args in ("", "invalid", H + " nope", H + " base extra"):
                self.assertTrue(plugin.direct_evidence(args).startswith("Usage:"))
            call.assert_not_called()

    def test_direct_command_failure_no_false_status(self):
        with patch.object(plugin, "verify_transaction", side_effect=TimeoutError):
            self.assertIn("No transaction status or value established", plugin.direct_evidence(H))

if __name__ == "__main__":
    unittest.main()
