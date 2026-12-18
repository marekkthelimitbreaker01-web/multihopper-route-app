import unittest
from app import get_quote

class TestMultiHopperQuote(unittest.TestCase):
    def test_sol_to_usdc_quote(self):
        res = get_quote("SOL", "USDC", 1.0)
        self.assertEqual(res["from"], "SOL")
        self.assertEqual(res["to"], "USDC")
        self.assertGreater(res["outAmount"], 0)
        self.assertGreater(res["estimatedIntegratorFee"], 0)

if __name__ == "__main__":
    unittest.main()
