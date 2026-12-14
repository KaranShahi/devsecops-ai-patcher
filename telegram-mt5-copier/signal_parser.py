"""Turn a free-text Telegram signal into a structured Signal. Pure Python, no deps."""
import re
from dataclasses import dataclass, field
from typing import List, Optional

ALIASES = {"GOLD": "XAUUSD", "XAU": "XAUUSD", "SILVER": "XAGUSD", "XAG": "XAGUSD",
           "US30": "US30", "DOW": "US30", "NAS100": "NAS100", "NASDAQ": "NAS100",
           "BTC": "BTCUSD", "ETH": "ETHUSD", "OIL": "USOIL", "WTI": "USOIL"}
FOREX = {a + b for a in ("EUR", "GBP", "AUD", "NZD", "USD", "CAD", "CHF", "JPY")
         for b in ("EUR", "GBP", "AUD", "NZD", "USD", "CAD", "CHF", "JPY") if a != b}
NUM = r"(\d+(?:[.,]\d+)?)"


@dataclass
class Signal:
    symbol: str
    side: str                     # BUY | SELL
    entry: Optional[float] = None  # None => market
    order_kind: str = "MARKET"    # MARKET | LIMIT | STOP
    sl: Optional[float] = None
    tps: List[float] = field(default_factory=list)


def _f(s: str) -> float:
    return float(s.replace(",", "."))


def _find_symbol(text: str) -> Optional[str]:
    up = text.upper()
    for tok in re.findall(r"[A-Z0-9]{3,10}", up):
        if tok in FOREX:
            return tok
        if tok in ALIASES:
            return ALIASES[tok]
        if re.fullmatch(r"[A-Z]{6}", tok) and tok[:3] in {x[:3] for x in FOREX}:
            return tok
    return None


def parse_signal(text: str) -> Optional[Signal]:
    """Return a Signal, or None if the message isn't a complete, sane signal."""
    if not text:
        return None
    t = text.upper()
    side_m = re.search(r"\b(BUY|SELL)(?:\s+(LIMIT|STOP))?\b", t)
    symbol = _find_symbol(t)
    if not side_m or not symbol:
        return None
    side = side_m.group(1)
    kind = side_m.group(2) or "MARKET"

    entry = None
    m = re.search(r"(?:BUY|SELL)(?:\s+(?:LIMIT|STOP))?\s*(?:[A-Z]{3,10})?\s*(?:@|AT|NOW)?\s*" + NUM, t) \
        or re.search(r"(?:ENTRY|PRICE|@)\s*[:=]?\s*" + NUM, t)
    if m:
        entry = _f(m.group(1))
    sl_m = re.search(r"\b(?:SL|STOP\s*LOSS|STOPLOSS)\s*[:=@]?\s*" + NUM, t)
    sl = _f(sl_m.group(1)) if sl_m else None
    tps = [_f(x) for x in re.findall(r"\bTP\s*\d?\s*[:=@]?\s*" + NUM, t)]
    tps += [_f(x) for x in re.findall(r"TAKE\s*PROFIT\s*\d?\s*[:=@]?\s*" + NUM, t)]

    if entry is None and kind != "MARKET":
        return None  # pending order without a price is unusable
    # sanity: SL/TP must be on the correct side of entry (when entry known)
    if entry is not None and sl is not None:
        if (side == "BUY" and sl >= entry) or (side == "SELL" and sl <= entry):
            return None
        if any((side == "BUY" and tp <= entry) or (side == "SELL" and tp >= entry) for tp in tps):
            return None
    return Signal(symbol, side, entry, kind, sl, tps)
