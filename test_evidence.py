import unittest
from evidence import verify_transaction, format_agent_report
H = "0x"+"ab"*32
B = "0x"+"cd"*32
A = "0x"+"12"*20
Z = "0x"+"34"*20
P = {"a":"a","b":"b"}
def fixture(url, method, params):
    if method=="eth_chainId": return "0x1"
    if method=="eth_getTransactionReceipt":
        return {"transactionHash":H,"blockNumber":"0x10","blockHash":B,"status":"0x1","gasUsed":"0x5208","from":A,"to":Z}
    if method=="eth_getTransactionByHash": return {"hash":H,"blockHash":B,"blockNumber":"0x10","from":A,"to":Z,"value":"0x1"}
    if method=="eth_getBlockByNumber": return {"hash":B,"transactions":[H]}
class Tests(unittest.TestCase):
    def test_agreement(self):
        self.assertEqual(verify_transaction(H,call=fixture,providers=P)["verdict"],"provider_agreement")
    def test_disagreement(self):
        def call(url,m,p):
            r=fixture(url,m,p)
            if url=="b" and m=="eth_getTransactionReceipt": r["status"]="0x0"
            return r
        self.assertEqual(verify_transaction(H,call=call,providers=P)["verdict"],"provider_disagreement")
    def test_unavailable(self):
        def call(url,m,p):
            if url=="b": raise TimeoutError()
            return fixture(url,m,p)
        self.assertEqual(verify_transaction(H,call=call,providers=P)["verdict"],"single_provider_only")
    def test_not_observed(self):
        def call(url,m,p):
            if m in ("eth_getTransactionReceipt","eth_getTransactionByHash"): return None
            return fixture(url,m,p)
        self.assertEqual(verify_transaction(H,call=call,providers=P)["verdict"],"not_observed")
    def test_wrong_chain(self):
        def call(url,m,p):
            if m=="eth_chainId": return "0x2"
            return fixture(url,m,p)
        self.assertEqual(verify_transaction(H,call=call,providers=P)["verdict"],"insufficient_evidence")
    def test_base_chain(self):
        def call(url,m,p):
            if m=="eth_chainId": return "0x2105"
            return fixture(url,m,p)
        r=verify_transaction(H,"base",call=call,providers=P)
        self.assertEqual(r["verdict"],"provider_agreement")
        self.assertEqual(r["chain_id"],8453)
    def test_robinhood_chain(self):
        def call(url,m,p):
            if m=="eth_chainId": return "0x1237"
            return fixture(url,m,p)
        r=verify_transaction(H,"robinhood",call=call,providers=P)
        self.assertEqual(r["verdict"],"provider_agreement")
        self.assertEqual(r["chain_id"],4663)
    def test_pending(self):
        def call(url,m,p):
            if m=="eth_getTransactionReceipt": return None
            if m=="eth_getTransactionByHash": return {"hash":H,"blockHash":None}
            return fixture(url,m,p)
        self.assertEqual(verify_transaction(H,call=call,providers=P)["verdict"],"pending_observed")
    def test_unsupported(self):
        with self.assertRaises(ValueError): verify_transaction(H,"unknown")
    def test_tx_block_mismatch(self):
        def call(url,m,p):
            r=fixture(url,m,p)
            if m=="eth_getTransactionByHash": r["blockHash"]="0x"+"ef"*32
            return r
        self.assertEqual(verify_transaction(H,call=call,providers=P)["verdict"],"insufficient_evidence")
    def test_value_disagreement(self):
        def call(url,m,p):
            r=fixture(url,m,p)
            if url=="b" and m=="eth_getTransactionByHash": r["value"]="0x2"
            return r
        self.assertEqual(verify_transaction(H,call=call,providers=P)["verdict"],"provider_disagreement")
    def test_duplicate_endpoint(self):
        with self.assertRaises(ValueError):verify_transaction(H,call=fixture,providers={"a":"same","b":"same"})
    def test_value_precision(self):
        def call(url,m,p):
            r=fixture(url,m,p)
            if m=="eth_getTransactionByHash": r["value"]=hex(10**25)
            return r
        r=verify_transaction(H,call=call,providers=P)
        self.assertEqual(r["observations"][0]["evidence"]["transaction_value_wei"],str(10**25))
    def test_summary_success(self):
        r=verify_transaction(H,call=fixture,providers=P)
        self.assertEqual(r["summary"]["receipt_status"],"success")
        self.assertEqual(r["summary"]["transaction_value_wei"],"1")
        self.assertIn("Receipt status: success",r["display_report"])
    def test_summary_disagreement(self):
        def call(url,m,p):
            r=fixture(url,m,p)
            if url=="b" and m=="eth_getTransactionReceipt": r["status"]="0x0"
            return r
        r=verify_transaction(H,call=call,providers=P)
        self.assertIsNone(r["summary"]["receipt_status"])
        self.assertIsNone(r["summary"]["transaction_value_wei"])
        self.assertIn("undetermined",r["display_report"])
    def test_invalid_hash(self):
        with self.assertRaises(ValueError): verify_transaction("malformed")
    def test_compact_report(self):
        r=verify_transaction(H,call=fixture,providers=P)
        compact=format_agent_report(r)
        self.assertNotIn("observations",compact)
        self.assertEqual(compact["summary"],r["summary"])
        self.assertEqual(compact["display_report"],r["display_report"])
    def test_full_report(self):
        r=verify_transaction(H,call=fixture,providers=P)
        self.assertEqual(format_agent_report(r,"full"),r)
        with self.assertRaises(ValueError): format_agent_report(r,"invalid")
if __name__=="__main__": unittest.main()
