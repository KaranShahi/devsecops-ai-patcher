# Telegram → MT5 signal copier

Listens to Telegram channels in real time (Telethon, MTProto push — no polling) and places the
trade on MetaTrader 5. Typical latency from message to order is well under a second.

## Setup
1. **Windows machine/VPS** with MT5 installed and logged in (the `MetaTrader5` Python package is Windows-only).
2. `pip install -r requirements.txt`
3. Get `TG_API_ID`/`TG_API_HASH` at https://my.telegram.org. Copy `.env.example` → `.env` and fill in.
4. `python main.py` — first run asks for your phone + login code. **Run with `DRY_RUN=true` first**
   and check `trades.log` parses your provider's format correctly.
5. Set `DRY_RUN=false` — trade on a **demo account first**.

## Safety built in
Stale-message filter, duplicate filter, SL/TP-side sanity check, slippage guard vs. signal entry,
max lot, max open trades, risk-% sizing from SL. Unparseable messages are ignored, never guessed.

## Running it unattended (24/7)
Run on a Windows VPS so it stays up when your PC is off. `run.bat` restarts the bot if it exits.
To start on boot: Task Scheduler → Create Task → *Run whether user is logged on or not*, trigger
*At startup*, action = `run.bat`. Make sure MT5 starts on boot too (Startup folder) with
"Allow algorithmic trading" enabled. Telegram and MT5 reconnects are automatic, and an error on
one message is logged and skipped rather than stopping the bot.

## Management updates
- `move SL to breakeven` / `set BE` / `break-even` → SL moves to each position's entry price, only if the
  trade is already in profit and the SL isn't already there.
- `close half` / `close 50%` / `take partial` → closes that fraction of the total volume. Positions with
  the nearest TP close first; it never leaves a sub-minimum remainder.
- `close worst` (e.g. `Close worst now again go Breakeven`) → closes the entry that is furthest underwater
  (all TP-split orders at that entry price); if the message also says breakeven, the SL on the remaining
  positions moves to entry. It needs 2+ distinct entries (e.g. after layering) so it can never close a
  single-entry trade outright.
- Only positions opened by this tool (magic number) are touched. The target symbol comes from the message,
  else the signal it replies to, else the latest signal. Anything unrecognised is ignored.

## Layering
`layer buy xauusd 3685, 3680, 3675` (symbol/side optional) places a **limit order at each price**, inheriting
the SL and TPs of the latest signal on that symbol (or use the ones in the message). Safeguards: needs an earlier
signal, side must match it, levels beyond the SL are rejected, max `MAX_LAYERS`, each layer risks only
`LAYER_RISK_PERCENT`, and unfilled layers auto-cancel after `LAYER_EXPIRY_HOURS`. A layer is never executed
as a market trade.

## Notes
- Signal formats vary by provider; edit `signal_parser.py` and add a test in `tests/` for yours.
- Never commit `.env` or `*.session` (git-ignored) — the session file is full access to your Telegram account.
- Signal copying is high-risk; most providers' results aren't what they advertise. This is not financial advice.
