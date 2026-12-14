"""Places orders on MT5. Requires Windows + the MetaTrader5 package + a logged-in terminal."""
import logging
import os
from signal_parser import Signal, Update

MAGIC = 52024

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

    def _lot(self, sym_info, entry: float, sl, risk_pct=None) -> float:
        c = self.cfg
        lot = c["fixed_lot"]
        if sl is not None:
            risk_money = mt5.account_info().balance * (risk_pct if risk_pct is not None else c["risk_percent"]) / 100
            ticks = abs(entry - sl) / sym_info.trade_tick_size
            loss_per_lot = ticks * sym_info.trade_tick_value
            if loss_per_lot > 0:
                lot = risk_money / loss_per_lot
        step = sym_info.volume_step
        lot = max(sym_info.volume_min, min(lot, c["max_lot"], sym_info.volume_max))
        return round(int(lot / step) * step, 2)

    def _ensure_connected(self):
        if mt5.terminal_info() is None or not mt5.terminal_info().connected:
            log.warning("MT5 disconnected, reinitialising")
            mt5.shutdown()
            if not mt5.initialize(login=int(os.environ["MT5_LOGIN"]), password=os.environ["MT5_PASSWORD"],
                                  server=os.environ["MT5_SERVER"]):
                raise RuntimeError(f"MT5 reconnect failed: {mt5.last_error()}")

    @staticmethod
    def _time(sig, expiry_hours):
        if sig.order_kind != "MARKET" and expiry_hours:
            import time
            return {"type_time": mt5.ORDER_TIME_SPECIFIED, "expiration": int(time.time() + expiry_hours * 3600)}
        return {"type_time": mt5.ORDER_TIME_GTC}

    def execute(self, sig: Signal, risk_pct=None, expiry_hours=None) -> list:
        c = self.cfg
        symbol = sig.symbol + c["suffix"]
        if self.dry:
            log.info("[DRY RUN] %s", sig)
            return []
        self._ensure_connected()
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
        if sig.order_kind == "LIMIT" and ((buy and price >= tick.ask) or (not buy and price <= tick.bid)):
            log.warning("Limit %s is not on the passive side of market (%s/%s), skipping", price, tick.bid, tick.ask)
            return []
        lot = self._lot(info, mkt if sig.order_kind == "MARKET" else price, sig.sl, risk_pct)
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
                   "sl": sig.sl or 0.0, "tp": tp, "deviation": c["slippage"], "magic": MAGIC,
                   "comment": "tg-copier", **self._time(sig, expiry_hours),
                   "type_filling": mt5.ORDER_FILLING_IOC if sig.order_kind == "MARKET" else mt5.ORDER_FILLING_RETURN}
            r = mt5.order_send(req)
            ok = r is not None and r.retcode == mt5.TRADE_RETCODE_DONE
            log.info("%s %s %s lot=%s tp=%s -> %s", "OK" if ok else "FAIL", sig.side, symbol, per, tp,
                     r.retcode if r else mt5.last_error())
            results.append(r)
        return results

    # ---- management updates -------------------------------------------------
    def _positions(self, symbol: str):
        pos = mt5.positions_get(symbol=symbol + self.cfg["suffix"]) or []
        return [p for p in pos if p.magic == MAGIC]  # only trades this tool opened

    def apply_update(self, upd: Update, symbol: str):
        if self.dry:
            log.info("[DRY RUN] %s %s", upd, symbol)
            return
        self._ensure_connected()
        pos = self._positions(symbol)
        if not pos:
            log.warning("%s: no open copier positions on %s", upd.action, symbol)
            return
        if upd.action == "BREAKEVEN":
            self._breakeven(pos)
        elif upd.action == "CLOSE_PARTIAL":
            self._close_fraction(pos, upd.fraction)
        elif upd.action == "CLOSE_WORST":
            self._close_worst(pos, symbol, upd.then_breakeven)

    def _breakeven(self, positions):
        for p in positions:
            buy = p.type == mt5.POSITION_TYPE_BUY
            tick = mt5.symbol_info_tick(p.symbol)
            cur = tick.bid if buy else tick.ask
            if (cur <= p.price_open) if buy else (cur >= p.price_open):
                log.warning("#%s not in profit yet (price %s, open %s), BE skipped", p.ticket, cur, p.price_open)
                continue
            if p.sl and ((p.sl >= p.price_open) if buy else (p.sl <= p.price_open)):
                continue  # already at or beyond breakeven
            r = mt5.order_send({"action": mt5.TRADE_ACTION_SLTP, "position": p.ticket,
                                "symbol": p.symbol, "sl": p.price_open, "tp": p.tp})
            log.info("BE #%s sl->%s: %s", p.ticket, p.price_open, r.retcode if r else mt5.last_error())

    def _close(self, p, vol) -> bool:
        buy = p.type == mt5.POSITION_TYPE_BUY
        tick = mt5.symbol_info_tick(p.symbol)
        r = mt5.order_send({"action": mt5.TRADE_ACTION_DEAL, "position": p.ticket, "symbol": p.symbol,
                            "volume": vol, "type": mt5.ORDER_TYPE_SELL if buy else mt5.ORDER_TYPE_BUY,
                            "price": tick.bid if buy else tick.ask, "deviation": self.cfg["slippage"],
                            "magic": MAGIC, "comment": "tg-copier close",
                            "type_filling": mt5.ORDER_FILLING_IOC})
        ok = r is not None and r.retcode == mt5.TRADE_RETCODE_DONE
        log.info("%s close %s of #%s -> %s", "OK" if ok else "FAIL", vol, p.ticket,
                 r.retcode if r else mt5.last_error())
        return ok

    def _close_worst(self, positions, symbol, then_be: bool):
        """Close the entry that is furthest underwater (all TP-split orders sharing that entry price),
        then optionally move the remaining positions' SL to breakeven. Needs 2+ distinct entries so a
        single-entry trade is never closed entirely by this command."""
        groups = {}
        for p in positions:
            groups.setdefault(round(p.price_open, 5), []).append(p)
        if len(groups) < 2:
            log.warning("CLOSE_WORST: only one entry open on %s, not closing the whole trade", symbol)
            return
        worst = min(groups.values(), key=lambda g: sum(p.profit for p in g) / sum(p.volume for p in g))
        for p in worst:
            self._close(p, p.volume)
        if then_be:
            self._breakeven(self._positions(symbol))

    def _close_fraction(self, positions, fraction: float):
        """Close `fraction` of the TOTAL volume. Positions with the nearest TP go first
        (whole positions where possible, since split TP orders are often at minimum lot)."""
        info = mt5.symbol_info(positions[0].symbol)
        step, vmin = info.volume_step, info.volume_min
        buy = positions[0].type == mt5.POSITION_TYPE_BUY
        total = sum(p.volume for p in positions)
        remaining = round(int(total * fraction / step) * step, 2)
        order = sorted(positions, key=lambda p: (p.tp == 0, p.tp if buy else -p.tp))
        for p in order:
            if remaining < vmin:
                break
            vol = p.volume if p.volume <= remaining else round(int(remaining / step) * step, 2)
            if vol < p.volume and p.volume - vol < vmin:
                vol = p.volume  # can't leave a sub-minimum remainder
            if vol > remaining + 1e-9 and vol != p.volume:
                continue
            ok = self._close(p, vol)
            if ok:
                remaining = round(remaining - vol, 2)
