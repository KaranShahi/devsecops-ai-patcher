import types
from types import SimpleNamespace as NS
import executor


def make_mt5(positions=(), orders=(), bid=3705.0, ask=3705.3, balance=10000.0, info=None, ret=10009,
             pending_ret=10008, filling_mode=2, tick=True):
    sent = []
    inf = dict(volume_step=0.01, volume_min=0.01, volume_max=100.0, point=0.01, digits=2, trade_tick_size=0.01,
               trade_tick_value=1.0, trade_stops_level=0, filling_mode=filling_mode)
    inf.update(info or {})
    def send(req):
        sent.append(req)
        code = pending_ret if req["action"] == 5 else ret
        return NS(retcode=code, comment="fake")
    m = types.SimpleNamespace(
        POSITION_TYPE_BUY=0, TRADE_ACTION_SLTP=1, TRADE_ACTION_DEAL=2, TRADE_ACTION_PENDING=5,
        ORDER_TYPE_BUY=0, ORDER_TYPE_SELL=1, ORDER_TYPE_BUY_LIMIT=2, ORDER_TYPE_SELL_LIMIT=3,
        ORDER_TYPE_BUY_STOP=4, ORDER_TYPE_SELL_STOP=5, ORDER_FILLING_FOK=0, ORDER_FILLING_IOC=1,
        ORDER_FILLING_RETURN=2, ORDER_TIME_GTC=0, ORDER_TIME_SPECIFIED=2, SYMBOL_FILLING_FOK=1,
        SYMBOL_FILLING_IOC=2, TRADE_RETCODE_DONE=10009, TRADE_RETCODE_PLACED=10008, last_error=lambda: None,
        terminal_info=lambda: NS(connected=True, trade_allowed=True),
        account_info=lambda: NS(balance=balance, login=1, margin_mode=2),
        positions_get=lambda symbol=None: [p for p in positions if symbol is None or p.symbol == symbol],
        orders_get=lambda **k: list(orders),
        symbol_info=lambda s: NS(**inf), symbol_select=lambda s, b: True,
        symbol_info_tick=lambda s: NS(bid=bid, ask=ask) if tick else None,
        order_send=send)
    return m, sent


def make_ex(mt5mod, **cfg):
    executor.mt5 = mt5mod
    ex = executor.Executor.__new__(executor.Executor)
    ex.cfg = {"suffix": "", "slippage": 30, "dry_run": False, "fixed_lot": 0.01, "max_lot": 1.0, "max_open": 30,
              "risk_percent": 1.0, "entry_tol": 100, "max_risk_multiple": 2, **cfg}
    ex.dry = False
    return ex
