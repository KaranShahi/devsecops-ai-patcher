"""Places orders on MT5. Requires Windows + the MetaTrader5 package + a logged-in terminal.

All MT5 calls are serialised: callers use `Executor.pool` (a single worker thread) and every public
method also takes a lock, because the MetaTrader5 package is not documented as thread-safe and the
max-open check must not race with another signal."""
import logging
import math
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal, ROUND_FLOOR

from config import ConfigError, EXIT_CONFIG  # noqa: F401  (re-exported)
from signal_parser import Signal, Update

MAGIC = 52024
INFO_TTL = 5.0        # seconds a symbol_info is reused
CONN_CHECK_S = 5.0    # at most one terminal_info() health check per this many seconds
TAG_RE = re.compile(r"^tg-(\d+)")

log = logging.getLogger("executor")
mt5 = None  # imported lazily so DRY_RUN works on any OS


class _Dry:
    retcode, comment = 0, "dry-run"


DRY_RESULT = _Dry()


class Results(list):
    """order_send results of one signal; .tag is the comment shared by every order of that signal."""
    tag = None


# ---- volume maths (Decimal: no float truncation, any volume_step) -------------------------------
def floor_units(x, step) -> int:
    """Whole `step`s in x, tolerant of float noise (0.30/3 -> 0.0999999 still gives 10 steps of 0.01)."""
    return int((Decimal(str(x)) / Decimal(str(step)) + Decimal("1e-9")).to_integral_value(rounding=ROUND_FLOOR))


def to_volume(units: int, step) -> float:
    d = Decimal(str(step))
    return float((d * units).quantize(d))


class Executor:
    _lock = threading.RLock()
    _last_ok = float("-inf")
    _ti = None
    _sid = 0

    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.dry = cfg["dry_run"]
        self.pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="mt5")
        if not self.dry:
            global mt5
            import MetaTrader5 as mt5  # noqa
            self.pool.submit(self._connect).result()

    # ---- connection ------------------------------------------------------------------------
    def _connect(self):
        try:
            login, pw, server = int(os.environ["MT5_LOGIN"]), os.environ["MT5_PASSWORD"], os.environ["MT5_SERVER"]
        except (KeyError, ValueError) as e:
            raise ConfigError(f"MT5_LOGIN / MT5_PASSWORD / MT5_SERVER missing or invalid in .env ({e!r})")
        if not mt5.initialize(login=login, password=pw, server=server):
            raise RuntimeError(f"MT5 init failed: {mt5.last_error()}")
        ai = mt5.account_info()
        if ai is None:
            raise RuntimeError("MT5 account_info() returned None")
        hedging = getattr(mt5, "ACCOUNT_MARGIN_MODE_RETAIL_HEDGING", 2)
        if ai.margin_mode != hedging:
            raise ConfigError(
                f"Account {ai.login} is not a hedging account (margin_mode={ai.margin_mode}). Per-TP legs and "
                "per-position management need hedging; on a netting account positions merge. Refusing to trade.")
        log.info("MT5 connected: %s (hedging)", ai.login)

    def _ensure_connected(self, force=False):
        now = time.monotonic()
        if not force and now - self._last_ok < CONN_CHECK_S:
            return
        ti = mt5.terminal_info()
        if ti is None or not ti.connected:
            log.warning("MT5 disconnected, reinitialising")
            mt5.shutdown()
            try:
                login, pw, server = int(os.environ["MT5_LOGIN"]), os.environ["MT5_PASSWORD"], os.environ["MT5_SERVER"]
            except (KeyError, ValueError) as e:
                raise ConfigError(f"MT5 credentials missing/invalid ({e!r})")
            if not mt5.initialize(login=login, password=pw, server=server):
                raise RuntimeError(f"MT5 reconnect failed: {mt5.last_error()}")
            ti = mt5.terminal_info()
        self._ti = ti
        self._last_ok = now

    def _sym(self, symbol, select=False):
        """symbol_info cached for INFO_TTL seconds (None if the symbol is unavailable)."""
        cache = self.__dict__.setdefault("_info_cache", {})
        hit = cache.get(symbol)
        now = time.monotonic()
        if hit and now - hit[0] < INFO_TTL:
            return hit[1]
        info = mt5.symbol_info(symbol)
        if info is not None and select and not mt5.symbol_select(symbol, True):
            info = None
        if info is not None:
            cache[symbol] = (now, info)
        return info

    # ---- helpers ---------------------------------------------------------------------------
    def _next_sid(self) -> int:
        now = int(time.time())
        self._sid = now if now > self._sid else self._sid + 1
        return self._sid

    @staticmethod
    def _filling(info, market: bool):
        """Pick a filling mode the symbol supports (info.filling_mode is a bitmask: 1=FOK, 2=IOC)."""
        if not market:
            return mt5.ORDER_FILLING_RETURN
        mode = getattr(info, "filling_mode", None)
        if mode is None:
            return mt5.ORDER_FILLING_IOC
        if mode & getattr(mt5, "SYMBOL_FILLING_IOC", 2):
            return mt5.ORDER_FILLING_IOC
        if mode & getattr(mt5, "SYMBOL_FILLING_FOK", 1):
            return mt5.ORDER_FILLING_FOK
        return mt5.ORDER_FILLING_RETURN

    @staticmethod
    def _norm(info, p):
        """Round a price to the symbol's tick size / digits (0 stays 0 = 'not set')."""
        if not p:
            return p
        ts = getattr(info, "trade_tick_size", 0) or getattr(info, "point", 0)
        digits = getattr(info, "digits", None)
        if ts:
            p = round(p / ts) * ts
        return round(p, digits) if digits is not None else p

    def _size(self, info, price, sl, risk_pct):
        """Lot for this entry, or None if the trade must be skipped (min-lot risk too far above target)."""
        c = self.cfg
        step, vmin = info.volume_step, info.volume_min
        lot, risk_money, loss_per_lot = c["fixed_lot"], None, 0.0
        if sl is not None:
            risk_money = mt5.account_info().balance * (risk_pct if risk_pct is not None else c["risk_percent"]) / 100
            ts = getattr(info, "trade_tick_size", 0) or info.point
            loss_per_lot = abs(price - sl) / ts * info.trade_tick_value
            if loss_per_lot > 0:
                lot = risk_money / loss_per_lot
        lot = min(lot, c["max_lot"], info.volume_max)
        units = floor_units(lot, step)
        if to_volume(units, step) < vmin:
            vol = vmin
            if loss_per_lot > 0 and not c.get("copy_exact") and vol * loss_per_lot > c.get("max_risk_multiple", 2) * risk_money:
                log.warning("Skipping: minimum lot %s risks %.2f, more than %sx the target risk %.2f",
                            vol, vol * loss_per_lot, c.get("max_risk_multiple", 2), risk_money)
                return None
            return vol
        return to_volume(units, step)

    @staticmethod
    def _time(sig, expiry_hours):
        if sig.order_kind != "MARKET" and expiry_hours:
            return {"type_time": mt5.ORDER_TIME_SPECIFIED, "expiration": int(time.time() + expiry_hours * 3600)}
        return {"type_time": mt5.ORDER_TIME_GTC}

    def _open_count(self) -> int:
        pos = [p for p in (mt5.positions_get() or []) if p.magic == MAGIC]
        orders = [o for o in (mt5.orders_get() or []) if o.magic == MAGIC]
        return len(pos) + len(orders)

    def count_ok(self, results) -> int:
        """How many results mean 'order accepted' (dry-run results count as accepted)."""
        if self.dry:
            return len(results)
        return sum(1 for r in results if self._ok(r, pending=True))

    @staticmethod
    def _ok(r, pending: bool) -> bool:
        if r is None:
            return False
        codes = [mt5.TRADE_RETCODE_DONE]
        if pending:
            codes.append(getattr(mt5, "TRADE_RETCODE_PLACED", 10008))  # pending orders answer PLACED, not DONE
        return r.retcode in codes

    # ---- new signals -------------------------------------------------------------------------
    def execute(self, sig: Signal, risk_pct=None, expiry_hours=None, force_passive=False) -> list:
        c = self.cfg
        symbol = sig.symbol + c["suffix"]
        if self.dry:
            log.info("[DRY RUN] %s", sig)
            return [DRY_RESULT]
        with self._lock:
            return self._execute(sig, symbol, risk_pct, expiry_hours, force_passive=force_passive)

    def _execute(self, sig, symbol, risk_pct, expiry_hours, tag=None, force_zone=False, force_passive=False) -> list:
        c = self.cfg
        exact = bool(c.get("copy_exact"))   # send what the signal says; the broker decides what is valid
        self._ensure_connected()
        if getattr(self._ti, "trade_allowed", True) is False:
            log.error("Algo trading is disabled in the MT5 terminal (enable the 'Algo Trading' button), skipping")
            return []
        info = self._sym(symbol, select=True)
        if info is None:
            log.error("Symbol %s not available on this broker", symbol)
            return []
        tick = mt5.symbol_info_tick(symbol)
        if tick is None or not tick.ask or not tick.bid:
            log.error("No price for %s right now, skipping", symbol)
            return []
        buy = sig.side == "BUY"
        mkt = tick.ask if buy else tick.bid
        kinds = {("BUY", "LIMIT"): mt5.ORDER_TYPE_BUY_LIMIT, ("BUY", "STOP"): mt5.ORDER_TYPE_BUY_STOP,
                 ("SELL", "LIMIT"): mt5.ORDER_TYPE_SELL_LIMIT, ("SELL", "STOP"): mt5.ORDER_TYPE_SELL_STOP,
                 ("BUY", "MARKET"): mt5.ORDER_TYPE_BUY, ("SELL", "MARKET"): mt5.ORDER_TYPE_SELL}
        otype = kinds[(sig.side, sig.order_kind)]
        market = sig.order_kind == "MARKET"
        point = getattr(info, "point", 0.01)
        price = mkt if market else self._norm(info, sig.entry)
        if market and sig.entry is not None and (not exact or force_zone):
            ends = [sig.entry] + ([sig.entry2] if sig.entry2 is not None else [])
            tol = c.get("entry_tol", 100) * point + (tick.ask - tick.bid)   # spread is part of the zone
            if not (min(ends) - tol <= mkt <= max(ends) + tol):
                log.warning("Price %s outside signal entry zone %s (+/-%s), skipping", mkt, ends, tol)
                return []
        if (not exact or force_passive) and sig.order_kind == "LIMIT" and ((buy and price >= tick.ask) or (not buy and price <= tick.bid)):
            log.warning("Limit %s is not on the passive side of market (%s/%s), skipping", price, tick.bid, tick.ask)
            return []
        if not exact and sig.order_kind == "STOP" and ((buy and price <= tick.ask) or (not buy and price >= tick.bid)):
            log.warning("Stop %s is not beyond market (%s/%s), skipping", price, tick.bid, tick.ask)
            return []
        # SL / TP must sit on the right side of the real order price and respect the broker's stops level
        sl = self._norm(info, sig.sl) if sig.sl else None
        min_dist = getattr(info, "trade_stops_level", 0) * point
        if not exact and sl is not None and ((buy and sl >= price) or (not buy and sl <= price)):
            log.warning("SL %s is on the wrong side of price %s, skipping", sl, price)
            return []
        if not exact and sl is not None and abs(price - sl) < min_dist:
            log.warning("SL %s is closer than the broker stops level (%s) to %s, skipping", sl, min_dist, price)
            return []
        tps = []
        for tp in sig.tps:
            tp = self._norm(info, tp)
            if exact:
                tps.append(tp)
            elif (buy and tp <= price) or (not buy and tp >= price):
                log.warning("TP %s already passed / wrong side of price %s, dropped", tp, price)
            elif abs(tp - price) < min_dist:
                log.warning("TP %s closer than the broker stops level (%s), dropped", tp, min_dist)
            else:
                tps.append(tp)
        if sig.tps and not tps:
            log.warning("No usable TP left for %s, skipping", symbol)
            return []
        step, vmin = info.volume_step, info.volume_min
        if c.get("use_fixed_lot"):
            # FIXED_LOT is the volume of EACH order (one order per TP), exactly as configured
            tps = tps or [0.0]
            per = max(to_volume(floor_units(min(c["fixed_lot"], c["max_lot"], info.volume_max), step), step), vmin)
        else:
            lot = self._size(info, price, sl, risk_pct)
            if lot is None:
                return []
            # one order per TP, volume split evenly; if the lot is too small to give every
            # TP at least volume_min, use only the first TPs rather than oversizing the risk
            tps = tps or [0.0]
            lot_units = floor_units(lot, step)
            min_units = max(1, math.ceil(Decimal(str(vmin)) / Decimal(str(step)) - Decimal("1e-9")))
            n = len(tps) if exact else max(1, min(len(tps), lot_units // min_units))   # exact: every TP gets an order
            tps = tps[:n]
            per = max(to_volume(lot_units // n, step), vmin)
        if not exact and self._open_count() + len(tps) > c["max_open"]:
            log.warning("Max open trades (%s) would be exceeded by %s new orders, skipping", c["max_open"], len(tps))
            return []
        tag = tag or f"tg-{self._next_sid()}"
        fill = self._filling(info, market)
        results = []
        for tp in tps:   # back-to-back: everything above is prepared
            req = {"action": mt5.TRADE_ACTION_DEAL if market else mt5.TRADE_ACTION_PENDING,
                   "symbol": symbol, "volume": per, "type": otype, "price": price,
                   "sl": sl or 0.0, "tp": tp, "deviation": c["slippage"], "magic": MAGIC,
                   "comment": tag, **self._time(sig, expiry_hours), "type_filling": fill}
            r = mt5.order_send(req)
            ok = self._ok(r, pending=not market)
            log.info("%s %s %s lot=%s tp=%s [%s] -> %s %s", "OK" if ok else "FAIL", sig.side, symbol, per, tp, tag,
                     r.retcode if r else mt5.last_error(), "" if ok or r is None else getattr(r, "comment", ""))
            if r is None:
                self._last_ok = float("-inf")   # force a connection check next time
            results.append(r)
        out = Results(results)
        out.tag = tag
        return out

    # ---- management updates -------------------------------------------------------------------
    def _positions(self, symbol: str):
        pos = mt5.positions_get(symbol=symbol + self.cfg["suffix"]) or []
        return [p for p in pos if p.magic == MAGIC]  # only trades this tool opened

    def apply_update(self, upd: Update, symbol: str):
        if self.dry:
            log.info("[DRY RUN] %s %s", upd, symbol)
            return
        with self._lock:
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
            if tick is None:
                log.warning("#%s: no price, BE skipped", p.ticket)
                continue
            cur = tick.bid if buy else tick.ask
            if (cur <= p.price_open) if buy else (cur >= p.price_open):
                log.warning("#%s not in profit yet (price %s, open %s), BE skipped", p.ticket, cur, p.price_open)
                continue
            if p.sl and ((p.sl >= p.price_open) if buy else (p.sl <= p.price_open)):
                continue  # already at or beyond breakeven
            r = mt5.order_send({"action": mt5.TRADE_ACTION_SLTP, "position": p.ticket,
                                "symbol": p.symbol, "sl": p.price_open, "tp": p.tp})
            log.info("BE #%s sl->%s: %s %s", p.ticket, p.price_open, r.retcode if r else mt5.last_error(),
                     getattr(r, "comment", "") if r else "")

    def _close(self, p, vol) -> bool:
        buy = p.type == mt5.POSITION_TYPE_BUY
        tick = mt5.symbol_info_tick(p.symbol)
        if tick is None:
            log.warning("#%s: no price, close skipped", p.ticket)
            return False
        info = self._sym(p.symbol)
        r = mt5.order_send({"action": mt5.TRADE_ACTION_DEAL, "position": p.ticket, "symbol": p.symbol,
                            "volume": vol, "type": mt5.ORDER_TYPE_SELL if buy else mt5.ORDER_TYPE_BUY,
                            "price": tick.bid if buy else tick.ask, "deviation": self.cfg["slippage"],
                            "magic": MAGIC, "comment": "tg-copier close",
                            "type_filling": self._filling(info, True) if info is not None else mt5.ORDER_FILLING_IOC})
        ok = self._ok(r, pending=False)
        log.info("%s close %s of #%s -> %s %s", "OK" if ok else "FAIL", vol, p.ticket,
                 r.retcode if r else mt5.last_error(), "" if ok or r is None else getattr(r, "comment", ""))
        return ok

    def _entry_groups(self, positions, symbol):
        """Group positions by entry: by the 'tg-<id>' comment tag when present (one tag per signal entry, so
        market TP-split legs filled at slightly different prices stay together); untagged positions are
        clustered by price within a few points."""
        groups, untagged = {}, []
        for p in positions:
            m = TAG_RE.match(getattr(p, "comment", "") or "")
            if m:
                groups.setdefault(("tag", m.group(1)), []).append(p)
            else:
                untagged.append(p)
        info = self._sym(symbol + self.cfg["suffix"])
        tol = 5 * (getattr(info, "point", 0.01) if info is not None else 0.01)
        cluster = []
        for p in sorted(untagged, key=lambda p: p.price_open):
            if cluster and p.price_open - cluster[-1].price_open > tol:
                groups[("px", cluster[0].price_open)] = cluster
                cluster = []
            cluster.append(p)
        if cluster:
            groups[("px", cluster[0].price_open)] = cluster
        return list(groups.values())

    def _close_worst(self, positions, symbol, then_be: bool):
        """Close the entry that is furthest underwater (all TP-split orders sharing that entry),
        then optionally move the remaining positions' SL to breakeven. Needs 2+ distinct entries so a
        single-entry trade is never closed entirely by this command."""
        groups = self._entry_groups(positions, symbol)
        if len(groups) < 2:
            log.warning("CLOSE_WORST: only one entry open on %s, not closing the whole trade", symbol)
            return
        worst = min(groups, key=lambda g: sum(p.profit for p in g) / sum(p.volume for p in g))
        for p in worst:
            self._close(p, p.volume)
        if then_be:
            self._breakeven(self._positions(symbol))

    def _close_fraction(self, positions, fraction: float):
        """Close `fraction` of the TOTAL volume. Positions with the nearest TP go first
        (whole positions where possible, since split TP orders are often at minimum lot)."""
        info = self._sym(positions[0].symbol)
        step, vmin = info.volume_step, info.volume_min
        vmin_u = max(1, floor_units(vmin, step))
        buy = positions[0].type == mt5.POSITION_TYPE_BUY
        units = {p.ticket: floor_units(p.volume, step) for p in positions}
        remaining = int((Decimal(sum(units.values())) * Decimal(str(fraction)) + Decimal("1e-9")).to_integral_value(rounding=ROUND_FLOOR))
        order = sorted(positions, key=lambda p: (p.tp == 0, p.tp if buy else -p.tp))
        for p in order:
            if remaining < vmin_u:
                break
            pu = units[p.ticket]
            u = pu if pu <= remaining else remaining
            if u < pu and pu - u < vmin_u:
                u = pu  # can't leave a sub-minimum remainder
            if u > remaining and u != pu:
                continue
            if self._close(p, to_volume(u, step) if u != pu else p.volume):
                remaining -= u

    # ---- a signal message was edited to add its SL / TPs ---------------------------------------
    def complete_trade(self, tag: str, sig: Signal) -> dict:
        """The channel edited a message we already traded (typically adding SL + TPs). Set the SL and TPs on the
        orders/positions that message opened (TP1 -> first order, TP2 -> second, ...). TPs that have no order yet
        get new orders, but market legs are only opened while price is still inside the signal's entry zone."""
        out = {"updated": 0, "opened": 0, "failed": 0, "found": 0, "extra_skipped": 0}
        if self.dry:
            log.info("[DRY RUN] complete %s with SL=%s TPs=%s", tag, sig.sl, sig.tps)
            out["dry"] = True
            return out
        with self._lock:
            self._ensure_connected()
            symbol = sig.symbol + self.cfg["suffix"]
            info = self._sym(symbol, select=True)
            if info is None:
                log.error("Symbol %s not available", symbol)
                return out
            pos = sorted((p for p in self._positions(sig.symbol) if p.comment == tag), key=lambda p: p.ticket)
            orders = sorted((o for o in (mt5.orders_get(symbol=symbol) or [])
                             if o.magic == MAGIC and o.comment == tag), key=lambda o: o.ticket)
            items = [("pos", p) for p in pos] + [("ord", o) for o in orders]
            out["found"] = len(items)
            if not items:
                log.warning("Edit for %s: no open orders/positions carry that tag (already closed?)", tag)
                return out
            sl = self._norm(info, sig.sl) if sig.sl else 0.0
            tps = [self._norm(info, t) for t in sig.tps]
            for i, (kind, it) in enumerate(items):
                tp = tps[i] if i < len(tps) else (getattr(it, "tp", 0.0) or 0.0)
                if kind == "pos":
                    req = {"action": mt5.TRADE_ACTION_SLTP, "position": it.ticket, "symbol": it.symbol,
                           "sl": sl or (it.sl or 0.0), "tp": tp}
                else:
                    req = {"action": getattr(mt5, "TRADE_ACTION_MODIFY", 7), "order": it.ticket, "symbol": it.symbol,
                           "price": it.price_open, "sl": sl or (it.sl or 0.0), "tp": tp,
                           "type_time": getattr(it, "type_time", 0), "expiration": getattr(it, "time_expiration", 0)}
                r = mt5.order_send(req)
                ok = self._ok(r, pending=True)
                out["updated" if ok else "failed"] += 1
                log.info("%s set SL=%s TP=%s on %s #%s [%s] -> %s %s", "OK" if ok else "FAIL", req["sl"], tp,
                         "position" if kind == "pos" else "order", it.ticket, tag,
                         r.retcode if r else mt5.last_error(), "" if ok or r is None else getattr(r, "comment", ""))
            extra = tps[len(items):]
            if extra:
                more = Signal(sig.symbol, sig.side, sig.entry, sig.order_kind, sig.sl, extra, sig.entry2)
                res = self._execute(more, symbol, None, None, tag=tag, force_zone=True)
                if res:
                    n_ok = sum(1 for r in res if self._ok(r, pending=sig.order_kind != "MARKET"))
                    out["opened"] += n_ok
                    out["failed"] += len(res) - n_ok
                else:
                    out["extra_skipped"] = len(extra)
                    log.warning("Edit for %s: %d extra TP leg(s) not opened (price outside the entry zone or blocked)",
                                tag, len(extra))
        return out
