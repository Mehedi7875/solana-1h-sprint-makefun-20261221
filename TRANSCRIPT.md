# AI build session — Solana 1H Bar Paper Sprint (Dec 21)

Verified live 2026-12-21: entryFeeUsd null (FREE, page says "Free
to enter"), $2 USDC escrow, top 10 paid, ends 2026-12-24 00:00
UTC, template solana-bars-1h / bars-forward-72h ranked by net_pnl.
162 submissions already in; leading titles are dip-buy /
mean-reversion bots (top score about +506), momentum rotation
entries mostly negative, so the entry is dip-led, not momentum-led.

Reused the vendored bars-replay SDK from the earlier same-template
entry. Simulated dip variants on the local dev bars of that kit
(24h dip threshold, hold length, position count/weight, breadth
gate): 24h dip of 4%+, 12-bar hold, up to four 15% positions was
the best of the grid (about -68 USDC, 11 trades, drawdown 1.7% on
that older dev window, versus -869 buy-and-hold there; the scored
window is future data, so this is a sanity check, not a promise).
Added an 8% stop-loss and a tiny pacing probe for the 8-trade
guardrail. Syntax/import tested. No fee, nothing paid; wallet
sign is the user's step.
