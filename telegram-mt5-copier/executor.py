"""Places orders on MT5. Requires Windows + the MetaTrader5 package + a logged-in terminal."""
import logging
import os
from signal_parser import Signal

log = logging.getLogger("executor")
mt5 = None  # imported lazily so DRY_RUN works on any OS


class Executor:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.dry = cfg["dry_run"]
        if not self.dry:
            global mt5
            import MetaTrader5 as mt5  # noqa
            if not mt5.initialize(login=int(os.environ["MT5_LOGIN"]),
                                  password=os.environ["MT5_PASSWORD"],
                                  server=os.environ["MT5_SERVER"]):
                raise RuntimeError(f"MT5 init failed: {mt5.last_error()}")
            log.info("MT5 connected: %s", mt5.account_info().login)

    def _lot(self, sym_info, entry: float, sl) -> float:
        c = self.cfg
        lot = c["fixed_lot"]
        if sl is not None:
            risk_money = mt5.account_info().balance * c["risk_percent"] / 100
            ticks = abs(entry - sl) / sym_info.trade_tick_size
            loss_per_lot = ticks * sym_info.trade_tick_value
            if loss_per_lot > 0:
                lot = risk_money / loss_per_lot
        step = sym_info.volume_step
        lot = max(sym_info.volume_min, min(lot, c["max_lot"], sym_info.volume_max))
        return round(int(lot / step) * step, 2)

    def execute(self, sig: Signal) -> list:
        c = self.cfg
        symbol = sig.symbol + c["suffix"]
        if self.dry:
            log.info("[DRY RUN] %s", sig)
            return []
        info = mt5.symbol_info(symbol)
        if info is None or not mt5.symbol_select(symbol, True):
            log.error("Symbol %s not available on this broker", symbol)
            return []
        if len(mt5.positions_get() or []) >= c["max_open"]:
            log.warning("Max open trades reached, skipping")
            return []
        tick = mt5.symbol_info_tick(symbol)
        buy = sig.side == "BUY"
        mkt = tick.ask if buy else tick.bid
        kinds = {("BUY", "LIMIT"): mt5.ORDER_TYPE_BUY_LIMIT, ("BUY", "STOP"): mt5.ORDER_TYPE_BUY_STOP,
                 ("SELL", "LIMIT"): mt5.ORDER_TYPE_SELL_LIMIT, ("SELL", "STOP"): mt5.ORDER_TYPE_SELL_STOP,
                 ("BUY", "MARKET"): mt5.ORDER_TYPE_BUY, ("SELL", "MARKET"): mt5.ORDER_TYPE_SELL}
        otype = kinds[(sig.side, sig.order_kind)]
        price = mkt if sig.order_kind == "MARKET" else sig.entry
        if sig.order_kind == "MARKET" and sig.entry is not None:
            ends = [sig.entry] + ([sig.entry2] if sig.entry2 is not None else [])
            tol = c["slippage"] * info.point
            if not (min(ends) - tol <= mkt <= max(ends) + tol):
                log.warning("Price %s outside signal entry zone %s (+/-%s), skipping", mkt, ends, tol)
                return []
        lot = self._lot(info, mkt if sig.order_kind == "MARKET" else price, sig.sl)
        # one order per TP, volume split evenly; if the lot is too small to give every
        # TP at least volume_min, use only the first TPs rather than oversizing the risk
        tps = sig.tps or [0.0]
        n = max(1, min(len(tps), int(round(lot / info.volume_min))))
        tps = tps[:n]
        per = round(int(lot / n / info.volume_step) * info.volume_step, 2) or info.volume_min
        results = []
        for tp in tps:
            req = {"action": mt5.TRADE_ACTION_DEAL if sig.order_kind == "MARKET" else mt5.TRADE_ACTION_PENDING,
                   "symbol": symbol, "volume": per, "type": otype, "price": price,
                   "sl": sig.sl or 0.0, "tp": tp, "deviation": c["slippage"], "magic": 52024,
                   "comment": "tg-copier", "type_time": mt5.ORDER_TIME_GTC,
                   "type_filling": mt5.ORDER_FILLING_IOC if sig.order_kind == "MARKET" else mt5.ORDER_FILLING_RETURN}
            r = mt5.order_send(req)
            ok = r is not None and r.retcode == mt5.TRADE_RETCODE_DONE
            log.info("%s %s %s lot=%s tp=%s -> %s", "OK" if ok else "FAIL", sig.side, symbol, per, tp,
                     r.retcode if r else mt5.last_error())
            results.append(r)
        return results
