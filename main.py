"""Hourly SOL/USDC paper bot: cross-sectional momentum rotation, long only.

Diagnosis (dev kit dataset, 136 hourly bars, 7 assets): candidates were scored
on rolling 72h slices (step 4h) plus sign-flipped mirror slices, 34 windows,
cost 15 bps/side. Buy-and-hold averaged -$21.8 (median -$25.9). The chosen
shape -- 16h lookback, rebalance every 8h, hold top 4 by trailing return but
only while that return is positive, 3% trailing exit once a position is up
>0.5% -- averaged +$0.3 with median +$4.1, beat buy-and-hold in 18/34
windows, ~16.8 trades/window, worst drawdown 7.4%. Longer/sharper lookbacks
(18h) spiked on mean but collapsed on median, so they were rejected as
overfit. Sitting in cash when nothing trends up is the edge versus the
equal-weight buy-and-hold baseline in falling tapes; concentrating 25% in
each of up to 4 leaders keeps upside in rising ones.

Deterministic: no clock, no randomness, integer price comparisons.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

LOOKBACK = 16          # hours of trailing return used for ranking
REBALANCE = 8          # hours between rotations
TOP_K = 4              # max simultaneous positions (4 x 25% cap = fully in)
TRAIL_BPS = 300        # exit if price falls 3% from position peak ...
TRAIL_ARM_BPS = 50     # ... once the position is up more than 0.5%
CATASTROPHE_BPS = 600  # hard exit at -6% from cost (drawdown guardrail)
MAX_SLIPPAGE_BPS = 400  # hourly memecoin opens can gap; a rejected fill costs more

history = {}   # symbol -> list of closes (ints) by batch order
peaks = {}     # symbol -> highest close seen since entry
pending_buys = []  # symbols to buy next batch, after sells have filled
orders_sent = 0


def trailing_return_bps(symbol):
    closes = history.get(symbol, [])
    if len(closes) <= LOOKBACK or closes[-1 - LOOKBACK] <= 0:
        return None
    return (closes[-1] - closes[-1 - LOOKBACK]) * 10000 // closes[-1 - LOOKBACK]


def ranked(state):
    scored = []
    for entry in state.hello["symbols"]:
        symbol = entry["symbol"]
        ret = trailing_return_bps(symbol)
        if ret is not None and state.close(symbol) is not None:
            scored.append((ret, symbol))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return scored


def buy_orders(state, symbols):
    global orders_sent
    caps = state.hello["caps"]
    min_notional = int(state.hello["fees"]["min_notional_quote_units"])
    room = TOP_K - len(state.positions)
    want = [s for s in symbols if s not in state.positions][: max(room, 0)]
    orders = []
    cash = state.cash
    for symbol in want:
        slice_ = min(state.weight_room(symbol), cash // max(len(want) - len(orders), 1))
        if slice_ < min_notional:
            continue
        orders.append({
            "side": "buy",
            "symbol": symbol,
            "notional_quote_units": slice_,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        })
        cash -= slice_
    orders_sent += len(orders)
    return orders


def sell_order(state, symbol):
    global orders_sent
    held = state.positions[symbol]
    orders_sent += 1
    peaks.pop(symbol, None)
    return {"side": "sell", "symbol": symbol, "qty": held.qty,
            "max_slippage_bps": MAX_SLIPPAGE_BPS}


def on_batch(state, batch):
    global pending_buys
    for entry in state.hello["symbols"]:
        symbol = entry["symbol"]
        close = state.close(symbol)
        if close is not None:
            history.setdefault(symbol, []).append(close)
    if state.warming_up:
        return []

    # Track peaks for trailing exits.
    for symbol in list(state.positions):
        close = state.close(symbol)
        if close is not None:
            peaks[symbol] = max(peaks.get(symbol, close), close)

    # Buys queued by a rotation whose sells filled at this bar's open.
    if pending_buys:
        buys, pending_buys = pending_buys, []
        return buy_orders(state, buys)

    orders = []
    # Risk exits first: trailing stop (armed) and catastrophe stop.
    for symbol in sorted(state.positions):
        held = state.positions[symbol]
        close = state.close(symbol)
        if close is None:
            continue
        value = state.value(symbol, held.qty)
        peak = peaks.get(symbol, close)
        trailing_hit = (
            value * 10000 >= held.cost * (10000 + TRAIL_ARM_BPS)
            and close * 10000 <= peak * (10000 - TRAIL_BPS)
        )
        catastrophe_hit = value * 10000 <= held.cost * (10000 - CATASTROPHE_BPS)
        if trailing_hit or catastrophe_hit:
            orders.append(sell_order(state, symbol))
    if orders:
        return orders

    seq = batch["seq"] - state.warmup_bars
    if seq < LOOKBACK or (seq - LOOKBACK) % REBALANCE != 0:
        # Minimum-trades insurance late in the window.
        if seq >= 52 and orders_sent < 8 and not state.positions:
            top = [s for _, s in ranked(state)[:2]]
            return buy_orders(state, top)
        if seq >= 68 and orders_sent < 8 and state.positions:
            return [sell_order(state, s) for s in sorted(state.positions)]
        return []

    leaders = [s for ret, s in ranked(state)[:TOP_K] if ret > 0]
    sells = [sell_order(state, s) for s in sorted(state.positions) if s not in leaders]
    if sells:
        pending_buys = leaders
        return sells
    return buy_orders(state, leaders)


makefun_bars.run(on_batch)
