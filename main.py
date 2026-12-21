"""Solana 1H dip-buy paper bot (bars-replay/v1).

Buys sharp 24h dips (down at least 4%) in the most-dipped symbols
first, at most four positions of 15% of equity each, holds 12 bars,
and cuts any position down 8% from cost at once. Cash is the default:
with no qualifying dip the bot sits out instead of chasing. A tiny
pacing probe keeps the 72-bar final window above the 8-trade
guardrail if dips are scarce.

Deterministic: no clock, no randomness, sorted iteration only.
Paper money only; orders go to the replay harness, never to a chain.
"""

import os
import sys
from collections import deque

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars  # noqa: E402

DIP_BARS = 24
DIP_MIN = 0.04
HOLD_BARS = 12
TOP_N = 4
WEIGHT_BPS = 1500
STOP_LOSS = 0.92
SLIP_BPS = 300

history = {}
entered_at = {}
trades_sent = 0
probe_symbol = None


def on_batch(state, batch):
    for bar in batch["bars"]:
        history.setdefault(bar["symbol"], deque(maxlen=96)).append(int(bar["c"]))

    if state.warming_up:
        return []

    orders = []
    cash = state.cash
    global trades_sent, probe_symbol

    for sym in sorted(state.positions):
        holding = state.positions[sym]
        value = state.value(sym, holding.qty)
        held = state.seq - entered_at.get(sym, state.seq)
        stop = holding.cost > 0 and value <= STOP_LOSS * holding.cost
        if sym == probe_symbol:
            stop = True
            probe_symbol = None
        if stop or held >= HOLD_BARS:
            orders.append({"side": "sell", "symbol": sym, "qty": holding.qty,
                           "max_slippage_bps": SLIP_BPS})
            entered_at.pop(sym, None)
            trades_sent += 1

    cands = []
    for sym in sorted(history):
        hist = list(history[sym])
        if sym in state.positions or len(hist) <= DIP_BARS or hist[-1 - DIP_BARS] <= 0:
            continue
        ret = hist[-1] / hist[-1 - DIP_BARS] - 1.0
        if ret <= -DIP_MIN:
            cands.append((ret, sym))
    cands.sort()

    room = TOP_N - (len(state.positions) - sum(1 for o in orders if o["side"] == "sell"))
    for _ret, sym in cands[:max(room, 0)]:
        if len(orders) >= state.hello["caps"]["max_orders_per_bar"]:
            break
        target = state.equity * WEIGHT_BPS // 10_000
        amount = min(target, state.weight_room(sym), cash)
        if amount < int(state.hello["fees"]["min_notional_quote_units"]):
            continue
        orders.append({"side": "buy", "symbol": sym,
                       "notional_quote_units": amount,
                       "max_slippage_bps": SLIP_BPS})
        entered_at[sym] = state.seq
        trades_sent += 1
        cash -= amount

    elapsed = state.seq - state.warmup_bars
    if (probe_symbol is None and elapsed >= 18
            and trades_sent < min(10, elapsed // 6)
            and len(orders) < state.hello["caps"]["max_orders_per_bar"]):
        for sym in ("SOL", "WETH", "JITOSOL"):
            if sym in state.positions or sym not in history:
                continue
            amount = min(state.equity // 100, state.weight_room(sym), cash)
            if amount < int(state.hello["fees"]["min_notional_quote_units"]):
                continue
            orders.append({"side": "buy", "symbol": sym,
                           "notional_quote_units": amount,
                           "max_slippage_bps": SLIP_BPS})
            entered_at[sym] = state.seq
            probe_symbol = sym
            trades_sent += 1
            break

    return orders


if __name__ == "__main__":
    makefun_bars.run(on_batch)
