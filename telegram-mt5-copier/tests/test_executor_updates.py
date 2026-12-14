import sys, pathlib, types
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import executor
from signal_parser import Update
from types import SimpleNamespace as NS


def fake_mt5(positions, bid=3705.0, ask=3705.3, vol_min=0.01):
    sent = []
    m = types.SimpleNamespace(
        POSITION_TYPE_BUY=0, TRADE_ACTION_SLTP=1, TRADE_ACTION_DEAL=2, ORDER_TYPE_BUY=0, ORDER_TYPE_SELL=1,
        ORDER_FILLING_IOC=1, TRADE_RETCODE_DONE=10009, last_error=lambda: None,
        terminal_info=lambda: NS(connected=True),
        positions_get=lambda symbol=None: positions,
        symbol_info=lambda s: NS(volume_step=0.01, volume_min=vol_min),
        symbol_info_tick=lambda s: NS(bid=bid, ask=ask),
        order_send=lambda req: (sent.append(req), NS(retcode=10009))[1])
    return m, sent


def pos(ticket, vol, tp, sl=3670.0, open_=3692.0, typ=0):
    return NS(ticket=ticket, volume=vol, tp=tp, sl=sl, price_open=open_, type=typ, magic=executor.MAGIC, symbol="XAUUSD")


def run(positions, upd, **kw):
    executor.mt5, sent = fake_mt5(positions, **kw)
    ex = executor.Executor.__new__(executor.Executor)
    ex.cfg, ex.dry = {"suffix": "", "slippage": 30}, False
    ex.apply_update(upd, "XAUUSD")
    return sent


def test_close_half_of_six_min_lot_positions_closes_three_nearest_tp():
    ps = [pos(i, 0.01, tp) for i, tp in enumerate([3700, 3706, 3719, 3734, 3750, 3770], 1)]
    sent = run(ps, Update("CLOSE_PARTIAL", fraction=0.5))
    assert [s["position"] for s in sent] == [1, 2, 3] and all(s["volume"] == 0.01 for s in sent)


def test_close_half_partial_volume_leaves_valid_remainder():
    sent = run([pos(1, 0.10, 3700)], Update("CLOSE_PARTIAL", fraction=0.5))
    assert sent[0]["volume"] == 0.05 and sent[0]["type"] == 1  # SELL closes a BUY


def test_breakeven_moves_sl_when_in_profit_only():
    sent = run([pos(1, 0.01, 3700)], Update("BREAKEVEN"), bid=3695.0)
    assert sent[0]["sl"] == 3692.0 and sent[0]["tp"] == 3700
    assert run([pos(1, 0.01, 3700)], Update("BREAKEVEN"), bid=3690.0) == []   # not in profit
    assert run([pos(1, 0.01, 3700, sl=3692.0)], Update("BREAKEVEN"), bid=3695.0) == []  # already BE
