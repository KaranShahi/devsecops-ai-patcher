"""Reproduces the real incident: 'Sell xauusd 3659-3667' posted, then edited ~5 min later to add TPs and SL."""
import asyncio, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from types import SimpleNamespace as NS
import executor
from config import load_config
from router import Router
from fakes import make_mt5, make_ex
import notify as n

FIRST = "Sell xauusd 3659-3667"
FULL = "Sell xauusd 3659-3667\n\nTp 3655\nTp 3650\nTp 3640\nTp 3620\nTp 3600\n\nSl 3680"
KEYS = ("copy_exact", "use_fixed_lot", "fixed_lot", "max_lot", "max_open", "slippage", "entry_tol",
        "max_risk_multiple", "risk_percent")


def stateful(bid):
    """fake MT5 whose positions_get reflects the orders that were sent"""
    positions = []
    m, sent = make_mt5(positions=positions, bid=bid, ask=bid + 0.3)
    inner = m.order_send
    def send(req):
        r = inner(req)
        if req["action"] == 2:                                   # market deal -> new position
            positions.append(NS(ticket=100 + len(positions), volume=req["volume"], tp=req["tp"], sl=req["sl"],
                                price_open=req["price"], type=req["type"], magic=executor.MAGIC,
                                comment=req["comment"], symbol=req["symbol"], profit=0.0))
        elif req["action"] == 1:                                 # SL/TP change
            for p in positions:
                if p.ticket == req["position"]:
                    p.sl, p.tp = req["sl"], req["tp"]
        return r
    m.order_send = send
    return m, sent, positions


def setup(bid):
    cfg = load_config({})
    m, sent, positions = stateful(bid)
    ex = make_ex(m, **{k: cfg[k] for k in KEYS})
    clock = type("C", (), {"t": 1_000_000.0, "__call__": lambda s: s.t})()
    return Router(ex, cfg, clock), ex, clock, sent, positions


def feed(r, clk, text, edit=False, mid=1):
    f = r.process_edit if edit else r.process
    asyncio.run(f(text, 1, mid, None, clk.t))


def test_edit_adds_sl_and_all_tps_while_price_in_zone():
    r, ex, clk, sent, positions = setup(bid=3660.0)
    feed(r, clk, FIRST)
    assert len(positions) == 1 and positions[0].tp == 0.0 and positions[0].sl == 0.0   # the incident
    feed(r, clk, FULL, edit=True)
    assert len(positions) == 5
    assert sorted(p.tp for p in positions) == [3600.0, 3620.0, 3640.0, 3650.0, 3655.0]
    assert all(p.sl == 3680.0 for p in positions) and all(p.volume == 0.01 for p in positions)
    assert len({p.comment for p in positions}) == 1


def test_edit_does_not_open_extra_legs_when_price_left_the_zone():
    r, ex, clk, sent, positions = setup(bid=3660.0)
    feed(r, clk, FIRST)
    ex_mt5 = executor.mt5
    ex_mt5.symbol_info_tick = lambda s: NS(bid=3630.0, ask=3630.3)     # price ran away before the edit
    feed(r, clk, FULL, edit=True)
    assert len(positions) == 1                                          # no late entries
    assert positions[0].sl == 3680.0 and positions[0].tp == 3655.0      # but the open order is protected


def test_same_or_typo_edit_does_nothing_and_second_edit_is_idempotent():
    r, ex, clk, sent, positions = setup(bid=3660.0)
    feed(r, clk, FIRST)
    feed(r, clk, FIRST + " ", edit=True)
    assert len(positions) == 1 and positions[0].tp == 0.0
    feed(r, clk, FULL, edit=True)
    feed(r, clk, FULL.replace("Tp 3600", "Tp 3600 "), edit=True)
    assert len(positions) == 5


def test_edit_that_turns_chatter_into_a_signal_trades_it_once():
    r, ex, clk, sent, positions = setup(bid=3660.0)
    feed(r, clk, "Now")                                  # ignored
    assert positions == []
    feed(r, clk, FULL, edit=True)
    assert len(positions) == 5


def test_notification_text():
    from signal_parser import parse_signal
    s = parse_signal(FULL)
    t = n.fmt_completed(s, {"found": 1, "updated": 1, "opened": 4, "failed": 0, "extra_skipped": 0}, False)
    assert "TRADE COMPLETED" in t and "4 extra" in t
    assert "NOT opened" in n.fmt_completed(s, {"found": 1, "updated": 1, "extra_skipped": 4}, False)
    assert n.fmt_completed(s, {}, True).startswith("DRY RUN")
