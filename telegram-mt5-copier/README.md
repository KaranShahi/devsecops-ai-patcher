# Telegram → MT5 signal copier

Listens to Telegram channels in real time (Telethon, MTProto push — no polling) and places the
trade on MetaTrader 5. Typical latency from message to order is well under a second.

## Setup
1. **Windows machine/VPS** with MT5 installed and logged in (the `MetaTrader5` Python package is Windows-only).
2. `pip install -r requirements.txt`
3. Get `TG_API_ID`/`TG_API_HASH` at https://my.telegram.org. Copy `.env.example` → `.env` and fill in.
   Keep comments in `.env` on their own lines (text after a value becomes part of the value; values are
   whitespace-stripped). `TG_CHANNELS` is comma separated: `@username` or a numeric ID — channel/supergroup
   numeric IDs need the `-100` prefix (e.g. `-1001234567890`).
4. `python main.py` — first run asks for your phone + login code. **Run with `DRY_RUN=true` first**
   and check `trades.log` parses your provider's format correctly.
5. Set `DRY_RUN=false` — trade on a **demo account first**.

## What counts as a signal
BUY/SELL next to a symbol (`buy xauusd ...`, `xauusd sell limit ...`; also `NAS100`, `US30`, `EURUSD.m`),
plus a **stop loss** (set `REQUIRE_SL=false` to allow none) and at least one TP, an explicit entry price or `NOW`.
`LIMIT` / `STOP` anywhere in the message makes it a pending order and then needs an entry price; otherwise it is
ignored (never turned into a market trade). Messages that talk about results ("TP1 hit", "cancel", "closed",
"+30 pips", "profit", "booked", "running", "done", "target reached") are never signals. Numbers may be `3,695`;
TPs may be `TP: 3700/3710/3720`.

## Copy-exact mode (`COPY_EXACT=true`, the default)
The bot does what the signal says and makes no trading decisions of its own: market signals execute
immediately (no entry-zone check), every TP gets an order, SL/TP/limit/stop prices are sent as written
(the broker accepts or rejects them), signals without an SL are traded, and there is no trade-count cap,
min-lot risk skip, layer cap or layer/update age limit. What it still does: recognise real signals (chatter
like "TP1 hit" is not a signal), ignore the same message seen twice, and use `FIXED_LOT` (0.01) for the volume of every order because signals don't carry one. Set `COPY_EXACT=false` to bring the safety checks back.

## Lot size
`USE_FIXED_LOT=true` (default): every order is `FIXED_LOT` (default 0.01). The bot opens one order per TP, so a
6-TP signal = 6 x 0.01 = 0.06 total. Set `USE_FIXED_LOT=false` to size from `RISK_PERCENT` and the SL distance instead.

## Safety built in (when COPY_EXACT=false)
Stale-message filter, duplicate filter (per chat + message id, and the same signal content within
`DEDUP_TTL_SEC`, default 120 s), SL/TP-side sanity check (also against the live price), broker stops-level check,
entry-zone guard (`ENTRY_TOLERANCE_POINTS` plus the current spread), max lot, max open trades, risk-% sizing from SL,
and a min-lot risk guard: if the broker's minimum lot would risk more than `MAX_RISK_MULTIPLE` x (default 2) the target
risk, the trade is skipped and logged. Prices are rounded to the symbol's tick size. Volume maths uses the symbol's
`volume_step` (0.001 works). Unparseable messages are ignored, never guessed.

- `MAX_OPEN_TRADES` (default 30) counts **legs**: this tool's open positions (magic number) plus its pending orders,
  plus the orders about to be sent. A 6-TP signal is 6.
- The account must be **hedging**; on a netting account the tool refuses to start (positions would merge).
- The terminal's "Algo Trading" button must be on, otherwise orders are skipped with a clear error.
- All MT5 calls run on one worker thread, so concurrent Telegram messages cannot interleave MT5 calls or race the
  max-open check. Symbol info is cached for a few seconds and the connection is checked at most every 5 s.
- Each signal entry's orders carry the comment `tg-<id>`, which is how `close worst` groups legs.

## Running it unattended (24/7)
Run on a Windows VPS so it stays up when your PC is off. `run.bat` restarts the bot if it exits.
To start on boot: Task Scheduler → Create Task → *Run whether user is logged on or not*, trigger
*At startup*, action = `run.bat`. Make sure MT5 starts on boot too (Startup folder) with
"Allow algorithmic trading" enabled. Telegram and MT5 reconnects are automatic, and an error on
one message is logged and skipped rather than stopping the bot. Configuration errors (bad `.env`, no saved Telegram
login when there is no terminal to ask for the code, netting account) exit with code 78 and `run.bat` does **not**
restart on it; run `python main.py` once by hand to create the Telegram session file first.

## Telegram alerts
With `NOTIFY=true` (default) the bot messages your own **Saved Messages** chat: when it starts/stops, when a trade is
placed, partly placed or rejected (with the broker's reason), when an update (breakeven / close) is processed,
and on errors. Alerts are sent after the order, never before. Set `NOTIFY_CHAT` to send them to another chat.
It can't tell you if the PC loses power or internet (nothing is running to send it).

## Edited messages
Some channels post `Sell xauusd 3659-3667` first and edit the TPs and SL into the same message minutes later. The bot
trades the first version straight away (as written), then watches edits: when the message gains an SL/TPs it sets the SL
and TP1 on the order it already opened, TP2.. on further orders. TPs that have no order yet are opened as extra orders
(one `FIXED_LOT` each) only while price is still inside the signal's entry zone; otherwise they are skipped and you are
told. Typo-only edits and edits of messages the bot never acted on are ignored (unless the edit makes it a valid signal).

## Management updates
- `move SL to breakeven` / `set BE` / `break-even` → SL moves to each position's entry price, only if the
  trade is already in profit and the SL isn't already there.
- `close half` / `close 50%` / `take partial` → closes that fraction of the total volume. Positions with
  the nearest TP close first; it never leaves a sub-minimum remainder.
- `close worst` (e.g. `Close worst now again go Breakeven`) → closes the entry that is furthest underwater
  (all TP-split orders at that entry price); if the message also says breakeven, the SL on the remaining
  positions moves to entry. It needs 2+ distinct entries (e.g. after layering) so it can never close a
  single-entry trade outright.
- Updates only apply when a signal for that symbol was actually executed within `LAYER_BASE_MAX_AGE_MIN`
  (default 720). Future/conditional wording ("remember to move SL to BE when TP1 hits", "if", "once", "will",
  "after") is not treated as a command.
- `close worst` groups legs by their `tg-<id>` comment (untagged positions are clustered within a few points).
- Only positions opened by this tool (magic number) are touched. The target symbol comes from the message,
  else the signal it replies to, else the latest signal. Anything unrecognised is ignored.

## Layering
**`layer sensibly please lads`** (a layer message with no prices) spreads `LAYER_COUNT` (default 5) limit entries evenly
across the entry zone of the latest signal (e.g. `Sell xauusd 3659-3667` -> 3659, 3661, 3663, 3665, 3667), using that
signal's SL and TPs. Layers the market has already passed are skipped ("you don't need to fill every layer"). Each layer is
its own entry, so `close worst` can close the one furthest in loss. Long messages that merely *talk about* layering
(lessons/explanations), "don't layer", and prices nowhere near the trade are ignored.

**Explicit prices:**
`layer buy xauusd 3685, 3680, 3675` (symbol/side optional) places a **limit order at each price**, inheriting
the SL and TPs of the latest signal on that symbol (or use the ones in the message). Safeguards: needs an earlier
signal, side must match it, levels beyond the SL are rejected, max `MAX_LAYERS`, each layer risks only
`LAYER_RISK_PERCENT`, and unfilled layers auto-cancel after `LAYER_EXPIRY_HOURS`. A layer is never executed
as a market trade. Layers inherit only a signal that was really placed (at least one order accepted) within
`LAYER_BASE_MAX_AGE_MIN`; "Layered" is only logged when orders were accepted.

## Notes
- Signal formats vary by provider; edit `signal_parser.py` and add a test in `tests/` for yours.
- Never commit `.env` or `*.session` (git-ignored) — the session file is full access to your Telegram account.
- Signal copying is high-risk; most providers' results aren't what they advertise. This is not financial advice.
