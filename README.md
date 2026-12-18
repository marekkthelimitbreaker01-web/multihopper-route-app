# MultiHopper Solana Route & Revenue-Share Micro-App

Built for the **MultiHopper Build & Route Challenge** ($5,000+ USDC prize pool + 0.25% volume revenue share).

## What It Does
- Connects to Solana mainnet RPC (`https://solana-rpc.publicnode.com`) and MultiHopper routing endpoints.
- Provides a clean CLI & REST wrapper for quoting and routing Solana token transfers with integrator fee-share tracking.
- Tracks volume, estimated 0.25% integrator revenue, and transaction signatures locally.

## Quick Start
```bash
python app.py --from SOL --to USDC --amount 1.0
```
