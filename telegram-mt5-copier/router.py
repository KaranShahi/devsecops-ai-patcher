"""Message -> action routing, independent of Telethon so it can be tested with fakes."""
import asyncio
import functools
import logging
import time

import notify as fmt
from collections import OrderedDict

from guards import BoundedSeen, ContentDedup, SignalState
from signal_parser import Signal, parse_layer, parse_signal, parse_update

log = logging.getLogger("router")


class Router:
    def __init__(self, ex, cfg: dict, clock=time.time, notify=None):
        self.ex, self.cfg, self.clock = ex, cfg, clock
        self.notify = notify   # async fn(text); alerts go to the user's own Telegram chat
        self.seen = BoundedSeen(5000)
        self.dedup = ContentDedup(cfg.get("dedup_ttl", 120), clock)
        self.executed = OrderedDict()   # (chat_id, msg_id) -> (tag, Signal) of signals we traded
        self.acted = OrderedDict()      # (chat_id, msg_id) of updates/layers already acted on
        self.state = SignalState(cfg.get("layer_base_max_age_min", 720) * 60, clock)

    async def _run(self, fn, *args):
        # every MT5 call goes through the executor's single worker thread (serialised)
        return await asyncio.get_running_loop().run_in_executor(getattr(self.ex, "pool", None), fn, *args)

    async def alert(self, text: str):
        """Send an alert; never lets a notification problem affect trading."""
        if not self.notify or not self.cfg.get("notify", True):
            return
        try:
            await asyncio.wait_for(self.notify(text), 10)
        except Exception as e:
            log.warning("Could not send Telegram alert: %s", e)

    def _lot_note(self) -> str:
        c = self.cfg
        return f"{c.get('fixed_lot', 0.01):g} per order" if c.get("use_fixed_lot") else "sized from risk %"

    def _placed(self, results) -> int:
        return self.ex.count_ok(results)

    async def process(self, text, chat_id, msg_id, reply_to, msg_ts):
        c = self.cfg
        age = self.clock() - msg_ts
        if age > c["max_age"] or not self.seen.add_if_new((chat_id, msg_id)):
            return
        await self._handle(text, chat_id, msg_id, reply_to, age)

    @staticmethod
    def _remember(d, key, val=True, cap=2000):
        d[key] = val
        while len(d) > cap:
            d.popitem(last=False)

    async def process_edit(self, text, chat_id, msg_id, reply_to, edit_ts):
        """A channel message was edited. Providers often post 'Sell xauusd 3659-3667' and add the TPs/SL by editing."""
        c = self.cfg
        age = self.clock() - edit_ts
        if age > c["max_age"]:
            return
        key = (chat_id, msg_id)
        rec = self.executed.get(key)
        if rec is None:
            if key in self.acted:
                return                      # an update/layer we already acted on: don't repeat it
            return await self._handle(text, chat_id, msg_id, reply_to, age)   # edit made it actionable
        tag, old = rec
        new = parse_signal(text, c.get("require_sl", True))
        if not new or new.symbol != old.symbol or new.side != old.side:
            return
        if new.sl == old.sl and new.tps == old.tps:
            return                          # nothing new (e.g. a typo fix)
        self._remember(self.executed, key, (tag, new))
        dry = getattr(self.ex, "dry", False)
        if not tag and not dry:
            return
        summary = await self._run(self.ex.complete_trade, tag, new)
        log.info("Message edited, trade %s completed: %s", tag, summary)
        await self.alert(fmt.fmt_completed(new, summary, dry))

    async def _handle(self, text, chat_id, msg_id, reply_to, age):
        c = self.cfg
        lay = parse_layer(text)
        if lay:
            self._remember(self.acted, (chat_id, msg_id))
            return await self._layer(lay, text, chat_id, reply_to)
        sig = parse_signal(text, c.get("require_sl", True))
        if sig:
            key = ContentDedup.key("sig", sig.symbol, sig.side, sig.order_kind, sig.entry, sig.entry2, sig.sl, tuple(sig.tps))
            if not self.dedup.claim(key):
                log.warning("Duplicate signal within %ss, ignored: %s", self.dedup.ttl, sig)
                return
            t0 = time.perf_counter()
            results = await self._run(self.ex.execute, sig)
            placed = self._placed(results)
            if placed:
                self.state.record_executed(chat_id, msg_id, sig)
                self._remember(self.executed, (chat_id, msg_id), (getattr(results, "tag", None), sig))
            else:
                self.dedup.release(key)   # nothing was placed: a repost may legitimately retry
            log.info("Executed %d order(s) in %.0f ms (message age %.1fs)", placed, (time.perf_counter() - t0) * 1000, age)
            await self.alert(fmt.fmt_signal(sig, results, self.ex.count_ok, getattr(self.ex, "dry", False), self._lot_note()))
            return
        upd = parse_update(text)
        if upd:
            symbol = self.state.resolve_symbol(upd.symbol, chat_id, reply_to)
            if not symbol:
                log.warning("Update %s but no known symbol, ignored", upd.action)
                return
            if not self.state.has_recent(symbol):
                log.warning("Update %s on %s but no signal executed in the last %s min, ignored",
                            upd.action, symbol, c.get("layer_base_max_age_min", 720))
                return
            self._remember(self.acted, (chat_id, msg_id))
            await self._run(self.ex.apply_update, upd, symbol)
            await self.alert(fmt.fmt_update(upd.action, symbol, getattr(self.ex, "dry", False)))
            return
        log.info("Ignored: %r", (text or "")[:60])

    async def _layer(self, lay, text, chat_id, reply_to):
        c = self.cfg
        symbol = self.state.resolve_symbol(lay.symbol, chat_id, reply_to)
        b = self.state.base_for(symbol) if symbol else None
        if not b:
            log.warning("Layer message but no executed signal for %s in the last %s min, ignored",
                        symbol, c.get("layer_base_max_age_min", 720))
            return
        side, sl, tps = lay.side or b.side, lay.sl or b.sl, lay.tps or b.tps
        if side != b.side:
            log.warning("Layer side %s differs from the open signal (%s), ignored", side, b.side)
            return
        zone = not lay.prices
        if zone:
            # "layer sensibly please lads": spread entries evenly across the latest signal's entry zone
            if b.entry is None or b.entry2 is None or b.entry == b.entry2:
                log.warning("Layer message with no prices, but the last %s signal has no entry zone to layer across", symbol)
                return
            lo, hi, n = min(b.entry, b.entry2), max(b.entry, b.entry2), max(2, c.get("layer_count", 5))
            prices = [round(lo + (hi - lo) * i / (n - 1), 6) for i in range(n)]
        else:
            prices = lay.prices[:c["max_layers"]]
            if b.entry:   # drop junk numbers (0.02 lots, pips...) that are nowhere near this trade's price
                prices = [p for p in prices if abs(p - b.entry) <= 0.05 * b.entry]
            if not prices:
                log.warning("Layer prices %s are not near the %s signal's price, ignored", lay.prices, symbol)
                return
        if not c.get("copy_exact") and sl and any((side == "BUY" and sl >= px) or (side == "SELL" and sl <= px) for px in prices):
            log.warning("Layer prices %s are beyond the SL %s, ignored", prices, sl)
            return
        key = ContentDedup.key("layer", symbol, side, tuple(prices), sl, tuple(tps))
        if not self.dedup.claim(key):
            log.warning("Duplicate layer message, ignored")
            return
        ok = 0
        for px in prices:
            fn = functools.partial(self.ex.execute, force_passive=True) if zone else self.ex.execute
            res = await self._run(fn, Signal(symbol, side, px, "LIMIT", sl, tps),
                                  c["layer_risk"], c["layer_expiry_h"])
            ok += 1 if self._placed(res) else 0
        if ok:
            log.info("Layered %s %s: %d of %d entries placed (%s)", side, symbol, ok, len(prices), prices)
            await self.alert(fmt.fmt_layer(side, symbol, prices, ok, getattr(self.ex, "dry", False)))
        else:
            self.dedup.release(key)
            log.warning("Layer %s %s at %s: no orders were placed", side, symbol, prices)
            await self.alert(fmt.fmt_layer(side, symbol, prices, 0, getattr(self.ex, "dry", False)))
