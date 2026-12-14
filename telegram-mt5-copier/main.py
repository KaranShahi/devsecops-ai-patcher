"""Listen to Telegram channels and mirror valid signals to MT5."""
import asyncio
import logging
import os
import sys

from dotenv import load_dotenv

from config import EXIT_CONFIG, ConfigError, load_config

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s",
                    handlers=[logging.StreamHandler(), logging.FileHandler("trades.log")])
log = logging.getLogger("main")

SESSION = "tg_session"


def _need(name: str) -> str:
    v = (os.environ.get(name) or "").strip()
    if not v:
        raise ConfigError(f"Set {name} in .env")
    return v


async def main():
    from telethon import TelegramClient, events
    from executor import Executor
    from router import Router

    cfg = load_config()
    if not cfg["channels"]:
        raise ConfigError("Set TG_CHANNELS in .env (channel @username, or numeric ID with the -100 prefix)")
    try:
        api_id = int(_need("TG_API_ID"))
    except ValueError:
        raise ConfigError("TG_API_ID must be a number")
    api_hash = _need("TG_API_HASH")
    ex = Executor(cfg)
    client = TelegramClient(SESSION, api_id, api_hash, connection_retries=None, retry_delay=2, auto_reconnect=True)
    chat = cfg["notify_chat"]
    chat = int(chat) if chat.lstrip("-").isdigit() else chat   # "me" = your Saved Messages

    async def notify_fn(text):
        await client.send_message(chat, text)

    router = Router(ex, cfg, notify=notify_fn)

    @client.on(events.NewMessage(chats=cfg["channels"]))
    async def handler(ev):
        try:
            await router.process(ev.raw_text, ev.chat_id, ev.message.id, ev.message.reply_to_msg_id,
                                 ev.message.date.timestamp())
        except Exception:
            log.exception("Failed handling message %s", getattr(ev.message, 'id', '?'))
            await router.alert("ERROR while handling a channel message - it may not have been traded. See trades.log.")

    @client.on(events.MessageEdited(chats=cfg["channels"]))
    async def edit_handler(ev):
        try:
            when = ev.message.edit_date or ev.message.date
            await router.process_edit(ev.raw_text, ev.chat_id, ev.message.id, ev.message.reply_to_msg_id,
                                      when.timestamp())
        except Exception:
            log.exception("Failed handling edit of message %s", getattr(ev.message, "id", "?"))
            await router.alert("ERROR while handling an edited channel message. See trades.log.")

    interactive = cfg["interactive_login"]
    interactive = sys.stdin is not None and sys.stdin.isatty() if interactive == "auto" else interactive == "true"
    await client.connect()
    if not await client.is_user_authorized():
        if not interactive:
            raise ConfigError(f"No logged-in Telegram session ({SESSION}.session) and no terminal to ask for the "
                              "login code. Run `python main.py` once by hand to log in (or set "
                              "TG_INTERACTIVE_LOGIN=true).")
        await client.start()  # first run asks for phone + login code
    log.info("Listening on %s | DRY_RUN=%s", cfg["channels"], cfg["dry_run"])
    from notify import fmt_start
    await router.alert(fmt_start(cfg["channels"], cfg["dry_run"]))
    try:
        await client.run_until_disconnected()
    finally:
        await router.alert("Copier stopped. Signals are NOT being copied until you start it again.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except ConfigError as e:
        log.error("Configuration error: %s", e)
        sys.exit(EXIT_CONFIG)
