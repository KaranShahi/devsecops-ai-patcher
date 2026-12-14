"""Message -> action routing, independent of Telethon so it can be tested with fakes."""
import asyncio
import logging
import time

from guards import BoundedSeen, ContentDedup, SignalState
from signal_parser import Signal, parse_layer, parse_signal, parse_update

log = logging.getLogger("router")


class Router:
    def __init__(self, ex, cfg: dict, clock=time.time):
        self.ex, self.cfg, self.clock = ex, cfg, clock
        self.seen = BoundedSeen(5000)
        self.dedup = ContentDedup(cfg.get("dedup_ttl", 120), clock)
        self.state = SignalState(cfg.get("layer_base_max_age_min", 720) * 60, clock)

    async def _run(self, fn, *args):
        # every MT5 call goes through the executor's single worker thread (serialised)
        return await asyncio.get_running_loop().run_in_executor(getattr(self.ex, "pool", None), fn, *args)

    def _placed(self, results) -> int:
        return self.ex.count_ok(results)

    async def process(self, text, chat_id, msg_id, reply_to, msg_ts):
        c = self.cfg
        age = self.clock() - msg_ts
        if age > c["max_age"] or not self.seen.add_if_new((chat_id, msg_id)):
            return
        lay = parse_layer(text)
        if lay:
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
            else:
                self.dedup.release(key)   # nothing was placed: a repost may legitimately retry
            log.info("Executed %d order(s) in %.0f ms (message age %.1fs)", placed, (time.perf_counter() - t0) * 1000, age)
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
            await self._run(self.ex.apply_update, upd, symbol)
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
        prices = lay.prices[:c["max_layers"]]
        if not c.get("copy_exact") and sl and any((side == "BUY" and sl >= px) or (side == "SELL" and sl <= px) for px in prices):
            log.warning("Layer prices %s are beyond the SL %s, ignored", prices, sl)
            return
        key = ContentDedup.key("layer", symbol, side, tuple(prices), sl, tuple(tps))
        if not self.dedup.claim(key):
            log.warning("Duplicate layer message, ignored")
            return
        ok = 0
        for px in prices:
            res = await self._run(self.ex.execute, Signal(symbol, side, px, "LIMIT", sl, tps),
                                  c["layer_risk"], c["layer_expiry_h"])
            ok += 1 if self._placed(res) else 0
        if ok:
            log.info("Layered %s %s: %d of %d entries placed (%s)", side, symbol, ok, len(prices), prices)
        else:
            self.dedup.release(key)
            log.warning("Layer %s %s at %s: no orders were placed", side, symbol, prices)
