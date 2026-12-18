import unittest
from unittest.mock import MagicMock, patch
from app import get_quote, MINTS


class TestMultiHopperQuote(unittest.TestCase):
    @patch("app.requests.get")
    def test_sol_to_usdc_quote_and_fee_share(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = {
            "outAmount": "55000000",  # 55.000000 USDC
            "priceImpactPct": "0.0001",
            "routePlan": [{"swapInfo": {"label": "Orca"}}],
        }
        mock_get.return_value = mock_resp

        res = get_quote("SOL", "USDC", 1.0, fee_bps=50)
        self.assertEqual(res["from"], "SOL")
        self.assertEqual(res["to"], "USDC")
        self.assertEqual(res["inAmount"], 1.0)
        self.assertEqual(res["outAmount"], 55.0)
        self.assertEqual(res["routePlanSteps"], 1)
        # 50 bps total fee -> 25 bps (0.25%) integrator share of 55.0 = 0.1375
        self.assertAlmostEqual(res["estimatedIntegratorFee"], 0.1375, places=6)

        called_params = mock_get.call_args.kwargs["params"]
        self.assertEqual(called_params["inputMint"], MINTS["SOL"])
        self.assertEqual(called_params["outputMint"], MINTS["USDC"])
        self.assertEqual(called_params["amount"], "1000000000")

    @patch("app.requests.get")
    def test_usdc_to_sol_decimals(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.raise_for_status.return_value = None
        mock_resp.json.return_value = {
            "outAmount": "1000000000",  # 1.0 SOL
            "priceImpactPct": "0.0",
            "routePlan": [],
        }
        mock_get.return_value = mock_resp

        res = get_quote("USDC", "SOL", 55.0)
        self.assertEqual(res["outAmount"], 1.0)
        called_params = mock_get.call_args.kwargs["params"]
        self.assertEqual(called_params["amount"], "55000000")


if __name__ == "__main__":
    unittest.main()
