# Dip Ledger, Cash by Default

Deterministic Solana 1H paper-trading bot for the make.fun
bars-replay/v1 harness (solana-bars-1h, bars-forward-72h, ranked by
net_pnl, long only).

It buys sharp 24h dips (down at least 4%), most-dipped first, at
most four positions of 15% of equity each, holds 12 bars, and cuts
any position down 8% from cost at once. Cash is the default: with
no qualifying dip it sits out instead of chasing momentum. A tiny
pacing probe keeps the 72-bar final window above the 8-trade
guardrail if dips are scarce. No clock, no randomness.

Run: `python3 -P -s main.py` (reads harness lines on stdin).
