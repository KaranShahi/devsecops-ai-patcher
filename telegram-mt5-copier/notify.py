"""Plain-text alert messages (sent to your own Telegram 'Saved Messages'). Pure functions, easy to test."""


def _n(x):
    return ("%g" % x) if isinstance(x, (int, float)) else str(x)


def _entry_text(sig) -> str:
    if sig.order_kind in ("LIMIT", "STOP"):
        return f"{sig.order_kind.lower()} @ {_n(sig.entry)}"
    if sig.entry is None:
        return "market, now"
    zone = _n(sig.entry) + (f"-{_n(sig.entry2)}" if sig.entry2 is not None else "")
    return f"market (signal entry {zone})"


def _signal_lines(sig, lot_note: str) -> str:
    tps = ", ".join(_n(t) for t in sig.tps) or "none"
    return f"{sig.side} {sig.symbol} - {_entry_text(sig)}\nSL {_n(sig.sl) if sig.sl else 'none'} | TP {tps}\nLot: {lot_note}"


def _reasons(results, ok_fn) -> str:
    out = []
    for r in results:
        if r is None:
            out.append("no reply from MT5")
        elif not ok_fn([r]):
            out.append(f"{getattr(r, 'comment', '') or 'rejected'} (code {getattr(r, 'retcode', '?')})")
    return "; ".join(dict.fromkeys(out))


def fmt_signal(sig, results, ok_fn, dry: bool, lot_note: str) -> str:
    body = _signal_lines(sig, lot_note)
    if dry:
        return f"DRY RUN (nothing traded)\nWould open: {body}"
    sent, placed = len(results), sum(1 for r in results if ok_fn([r]))
    if sent == 0:
        return f"NOT TRADED: {body}\nNo order was sent (price/limits/connection) - check trades.log."
    if placed == sent:
        return f"TRADE PLACED: {body}\nOrders: {placed}/{sent} accepted"
    if placed == 0:
        return f"REJECTED: {body}\nOrders: 0/{sent} accepted\nBroker said: {_reasons(results, ok_fn)}"
    return f"PARTLY PLACED: {body}\nOrders: {placed}/{sent} accepted\nProblem: {_reasons(results, ok_fn)}"


def fmt_update(action: str, symbol: str, dry: bool) -> str:
    names = {"BREAKEVEN": "Move SL to breakeven", "CLOSE_PARTIAL": "Close part of the trade",
             "CLOSE_WORST": "Close worst entry"}
    return f"{'DRY RUN - ' if dry else ''}Update: {names.get(action, action)} on {symbol}. Details in trades.log."


def fmt_layer(side: str, symbol: str, prices, ok: int, dry: bool) -> str:
    px = ", ".join(_n(p) for p in prices)
    if dry:
        return f"DRY RUN (nothing traded)\nWould layer {side} {symbol} at {px}"
    return (f"LAYERED: {side} {symbol} - {ok}/{len(prices)} entries placed at {px}" if ok
            else f"LAYER NOT PLACED: {side} {symbol} at {px} - check trades.log.")


def fmt_start(channels, dry: bool) -> str:
    return (f"Copier started. Listening on {len(channels)} channel(s).\n"
            f"Mode: {'DRY RUN - no trades will be placed' if dry else 'LIVE - trades WILL be placed'}")


def fmt_completed(sig, summary: dict, dry: bool) -> str:
    tps = ", ".join(_n(t) for t in sig.tps) or "none"
    head = f"{sig.side} {sig.symbol} - the channel edited its message\nSL {_n(sig.sl) if sig.sl else 'none'} | TP {tps}"
    if dry:
        return f"DRY RUN (nothing traded)\nWould add the SL/TPs to the open trade: {head}"
    lines = [f"TRADE COMPLETED: {head}"]
    if not summary.get("found"):
        return f"EDIT NOT APPLIED: {head}\nNo open order carries this signal's tag (already closed?)."
    lines.append(f"SL/TP set on {summary.get('updated', 0)} existing order(s)")
    if summary.get("opened"):
        lines.append(f"{summary['opened']} extra order(s) opened for the remaining TPs")
    if summary.get("extra_skipped"):
        lines.append(f"{summary['extra_skipped']} extra TP order(s) NOT opened: price is outside the entry zone")
    if summary.get("failed"):
        lines.append(f"{summary['failed']} order(s) FAILED - check trades.log")
    return "\n".join(lines)
