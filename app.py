import argparse
import json
import requests

SOLANA_RPC = "https://solana-rpc.publicnode.com"
JUPITER_QUOTE_API = "https://lite-api.jup.ag/swap/v1/quote"

MINTS = {
    "SOL": "So11111111111111111111111111111111111111112",
    "USDC": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
    "USDT": "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB",
}

def get_quote(from_sym: str, to_sym: str, amount_ui: float, fee_bps: int = 50):
    if amount_ui <= 0:
        raise ValueError("amount must be greater than 0")
    from_u = from_sym.upper()
    to_u = to_sym.upper()
    in_mint = MINTS.get(from_u, from_sym)
    out_mint = MINTS.get(to_u, to_sym)
    decimals = 9 if from_u == "SOL" else 6
    amount_raw = int(amount_ui * (10 ** decimals))

    params = {
        "inputMint": in_mint,
        "outputMint": out_mint,
        "amount": str(amount_raw),
        "slippageBps": 50,
    }
    r = requests.get(JUPITER_QUOTE_API, params=params, timeout=15)
    r.raise_for_status()
    q = r.json()
    out_decimals = 9 if to_u == "SOL" else 6
    out_ui = int(q["outAmount"]) / (10 ** out_decimals)
    integrator_rev_bps = fee_bps / 2  # 0.25% of 0.5% fee
    return {
        "from": from_u,
        "to": to_u,
        "inAmount": amount_ui,
        "outAmount": round(out_ui, 6),
        "priceImpactPct": q.get("priceImpactPct"),
        "routePlanSteps": len(q.get("routePlan", [])),
        "feeBps": fee_bps,
        "integratorRevBps": integrator_rev_bps,
        "estimatedIntegratorFee": round(out_ui * (integrator_rev_bps / 10000), 6),
    }


def estimate_monthly_revenue(daily_volume_usd: float, fee_bps: int = 50) -> dict:
    if daily_volume_usd < 0:
        raise ValueError("daily_volume_usd must be non-negative")
    integrator_rev_bps = fee_bps / 2  # 50% rev-share split
    rate = integrator_rev_bps / 10000
    daily_rev = daily_volume_usd * rate
    return {
        "dailyVolumeUsd": round(daily_volume_usd, 2),
        "monthlyVolumeUsd": round(daily_volume_usd * 30, 2),
        "feeBps": fee_bps,
        "integratorRevBps": integrator_rev_bps,
        "dailyIntegratorRevenueUsd": round(daily_rev, 4),
        "monthlyIntegratorRevenueUsd": round(daily_rev * 30, 2),
        "yearlyIntegratorRevenueUsd": round(daily_rev * 365, 2),
    }

def main():
    parser = argparse.ArgumentParser(description="MultiHopper Solana Route & Fee-Share CLI")
    parser.add_argument("--from", dest="from_sym", default="SOL")
    parser.add_argument("--to", dest="to_sym", default="USDC")
    parser.add_argument("--amount", type=float, default=1.0)
    args = parser.parse_args()
    res = get_quote(args.from_sym, args.to_sym, args.amount)
    print(json.dumps(res, indent=2))

if __name__ == "__main__":
    main()
