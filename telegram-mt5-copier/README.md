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

## Management updates
- `move SL to breakeven` / `set BE` / `break-even` → SL moves to each position's entry price, only if the
  trade is already in profit and the SL isn't already there.
- `close half` / `close 50%` / `take partial` → closes that fraction of the total volume. Positions with
  the nearest TP close first; it never leaves a sub-minimum remainder.
- Only positions opened by this tool (magic number) are touched. The target symbol comes from the message,
  else the signal it replies to, else the latest signal. Anything unrecognised is ignored.

## Notes
- Signal formats vary by provider; edit `signal_parser.py` and add a test in `tests/` for yours.
- Never commit `.env` or `*.session` (git-ignored) — the session file is full access to your Telegram account.
- Signal copying is high-risk; most providers' results aren't what they advertise. This is not financial advice.
