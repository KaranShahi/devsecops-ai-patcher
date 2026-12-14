"""Listen to Telegram channels and mirror valid signals to MT5."""
import asyncio
import logging
import os
import time

from dotenv import load_dotenv
from telethon import TelegramClient, events

from executor import Executor
from signal_parser import Signal, parse_layer, parse_signal, parse_update

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                    handlers=[logging.StreamHandler(), logging.FileHandler("trades.log")])
log = logging.getLogger("main")

CFG = {
    "dry_run": os.getenv("DRY_RUN", "true").lower() != "false",
    "risk_percent": float(os.getenv("RISK_PERCENT", 1)),
    "fixed_lot": float(os.getenv("FIXED_LOT", 0.01)),
    "max_lot": float(os.getenv("MAX_LOT", 1)),
    "max_open": int(os.getenv("MAX_OPEN_TRADES", 5)),
    "slippage": int(os.getenv("MAX_SLIPPAGE_POINTS", 30)),
    "suffix": os.getenv("SYMBOL_SUFFIX", ""),
}
LAYER_RISK = float(os.getenv("LAYER_RISK_PERCENT", 0.5))      # risk per layered entry
MAX_LAYERS = int(os.getenv("MAX_LAYERS", 5))
LAYER_EXPIRY_H = float(os.getenv("LAYER_EXPIRY_HOURS", 12))  # unfilled layers auto-cancel
MAX_AGE = int(os.getenv("MAX_SIGNAL_AGE_SEC", 30))
CHANNELS = [int(c) if c.lstrip("-").isdigit() else c
            for c in os.getenv("TG_CHANNELS", "").split(",") if c.strip()]


async def main():
    if not CHANNELS:
        raise SystemExit("Set TG_CHANNELS in .env (channel username or numeric ID)")
    ex = Executor(CFG)
    client = TelegramClient("tg_session", int(os.environ["TG_API_ID"]), os.environ["TG_API_HASH"],
                            connection_retries=None, retry_delay=2, auto_reconnect=True)
    seen = set()
    sym_by_msg = {}   # signal message id -> symbol, so replies like 'close half' find their trade
    last = {"symbol": None}
    base = {}   # symbol -> latest Signal, so layers can inherit its side / SL / TPs

    @client.on(events.NewMessage(chats=CHANNELS))
    async def handler(ev):
        try:
            await process(ev)
        except Exception:
            log.exception("Failed handling message %s", getattr(ev.message, 'id', '?'))

    async def process(ev):
        age = time.time() - ev.message.date.timestamp()
        if age > MAX_AGE or ev.message.id in seen:
            return
        seen.add(ev.message.id)
        loop = asyncio.get_running_loop()
        lay = parse_layer(ev.raw_text)
        if lay:
            symbol = lay.symbol or sym_by_msg.get(ev.message.reply_to_msg_id) or last["symbol"]
            b = base.get(symbol)
            if not b:
                log.warning("Layer message but no earlier signal for %s, ignored", symbol)
                return
            side, sl, tps = lay.side or b.side, lay.sl or b.sl, lay.tps or b.tps
            if side != b.side:
                log.warning("Layer side %s differs from the open signal (%s), ignored", side, b.side)
                return
            prices = lay.prices[:MAX_LAYERS]
            if sl and any((side == "BUY" and sl >= px) or (side == "SELL" and sl <= px) for px in prices):
                log.warning("Layer prices %s are beyond the SL %s, ignored", prices, sl)
                return
            for px in prices:
                await loop.run_in_executor(None, lambda px=px: ex.execute(
                    Signal(symbol, side, px, "LIMIT", sl, tps), LAYER_RISK, LAYER_EXPIRY_H))
            log.info("Layered %s %s at %s", side, symbol, prices)
            return
        sig = parse_signal(ev.raw_text)
        if sig:
            sym_by_msg[ev.message.id] = last["symbol"] = sig.symbol
            base[sig.symbol] = sig
            t0 = time.perf_counter()
            # MT5 calls are blocking; run off the event loop
            await loop.run_in_executor(None, ex.execute, sig)
            log.info("Executed in %.0f ms (message age %.1fs)", (time.perf_counter() - t0) * 1000, age)
            return
        upd = parse_update(ev.raw_text)
        if upd:
            symbol = upd.symbol or sym_by_msg.get(ev.message.reply_to_msg_id) or last["symbol"]
            if not symbol:
                log.warning("Update %s but no known symbol, ignored", upd.action)
                return
            await loop.run_in_executor(None, ex.apply_update, upd, symbol)
            return
        log.info("Ignored: %r", (ev.raw_text or "")[:60])

    await client.start()  # first run asks for phone + login code
    log.info("Listening on %s | DRY_RUN=%s", CHANNELS, CFG["dry_run"])
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
