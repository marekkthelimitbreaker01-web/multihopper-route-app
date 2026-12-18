# MultiHopper Solana Route & Revenue-Share Prototype

Prototype CLI + local web dashboard built for the **MultiHopper Build & Route Challenge** (Superteam Earn).

## Problem
Integrating Solana routing with transparent integrator fee-share projections usually requires boilerplate quoting, decimal conversion, and fee math before teams can validate unit economics.

## What's Implemented Now
- **`app.py` (CLI):** Queries live Solana quotes via Jupiter's public quote endpoint (`lite-api.jup.ag/swap/v1/quote`), handles token decimals (`SOL` = 9, `USDC`/`USDT` = 6), and computes the estimated **0.25% integrator share** (half of a 0.50% fee).
- **`server.py` (Web UI + JSON API):** Lightweight zero-framework HTTP dashboard serving `GET /` and `GET /api/quote?from=SOL&to=USDC&amount=1.0`.
- **`test_app.py` (Offline Unit Tests):** Mocked unit tests covering decimal scaling, route metadata, and 0.25% fee-share math. Runs in CI via GitHub Actions.

> **Note:** This repository is currently a read-only quoting and fee-share prototype. On-chain execution and registered MultiHopper integrator ID tracking are planned next steps (no wallet keys or signing are included here).

## Quick Start
```bash
pip install -r requirements.txt

# Run unit tests (offline, mocked)
python -m unittest -v test_app.py

# CLI quote
python app.py --from SOL --to USDC --amount 1.0

# Start local web dashboard (http://127.0.0.1:8787)
python server.py
```

## Example Output
```json
{
  "from": "SOL",
  "to": "USDC",
  "inAmount": 1.0,
  "outAmount": 55.306957,
  "priceImpactPct": "0.0000284745800698024267335923",
  "routePlanSteps": 1,
  "estimatedIntegratorFee": 0.138267
}
```
