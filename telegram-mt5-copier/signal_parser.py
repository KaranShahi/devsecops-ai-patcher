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
    entry: Optional[float] = None  # None => market; for a range, the first number
    order_kind: str = "MARKET"    # MARKET | LIMIT | STOP
    sl: Optional[float] = None
    tps: List[float] = field(default_factory=list)
    entry2: Optional[float] = None  # other end of an entry range, e.g. 3695-3688


def _f(s: str) -> float:
    return float(s.replace(",", "."))


def _find_symbol(text: str) -> Optional[str]:
    up = text.upper()
    for tok in re.findall(r"[A-Z0-9]{3,10}", up):
        if tok in FOREX:
            return tok
        if tok in set(ALIASES.values()):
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
    if re.search(r"\bLAYER", t):
        return None  # layering messages are handled by parse_layer, never as a market signal
    side_m = re.search(r"\b(BUY|SELL)(?:\s+(LIMIT|STOP))?\b", t)
    symbol = _find_symbol(t)
    if not side_m or not symbol:
        return None
    side = side_m.group(1)
    kind = side_m.group(2) or "MARKET"

    entry = None
    m = re.search(r"(?:BUY|SELL)(?:\s+(?:LIMIT|STOP))?\s*(?:[A-Z]{3,10})?\s*(?:@|AT|NOW)?\s*" + NUM, t) \
        or re.search(r"(?:ENTRY|PRICE|@)\s*[:=]?\s*" + NUM, t)
    entry2 = None
    if m:
        entry = _f(m.group(1))
        r = re.match(r"\s*(?:-|–|TO)\s*" + NUM, t[m.end():])
        if r:
            entry2 = _f(r.group(1))
    sl_m = re.search(r"\b(?:SL|STOP\s*LOSS|STOPLOSS)\s*[:=@]?\s*" + NUM, t)
    sl = _f(sl_m.group(1)) if sl_m else None
    tps = [_f(a or b) for a, b in re.findall(
        r"\b(?:TP|TAKE\s*PROFIT)\s*(?:\d\s*)?[:=@]\s*" + NUM + r"|\b(?:TP|TAKE\s*PROFIT)\d?\s+" + NUM, t)]

    if entry is None and kind != "MARKET":
        return None  # pending order without a price is unusable
    # sanity: SL/TP must be on the correct side of entry (when entry known)
    if entry is not None:
        ends = [entry] + ([entry2] if entry2 is not None else [])
        lo, hi = min(ends), max(ends)  # BUY: SL below lowest entry, TPs above highest; SELL mirrored
        if sl is not None and ((side == "BUY" and sl >= lo) or (side == "SELL" and sl <= hi)):
            return None
        if any((side == "BUY" and tp <= hi) or (side == "SELL" and tp >= lo) for tp in tps):
            return None
    return Signal(symbol, side, entry, kind, sl, tps, entry2=entry2)


@dataclass
class Update:
    action: str                    # BREAKEVEN | CLOSE_PARTIAL
    symbol: Optional[str] = None   # None => the symbol of the replied-to / latest signal
    fraction: float = 0.5          # for CLOSE_PARTIAL
    then_breakeven: bool = False   # for CLOSE_WORST: also move the survivors' SL to entry


def parse_update(text: str) -> Optional[Update]:
    """Recognise management messages: 'move SL to breakeven', 'close half'. Never matches a new signal."""
    if not text or parse_signal(text):
        return None
    t = text.upper()
    if re.search(r"\b(?:BUY|SELL)\b", t) and _find_symbol(t) and re.search(NUM, t):
        return None  # looks like a (malformed) new signal, not an update
    symbol = _find_symbol(t)
    be = bool(re.search(r"BREAK\s*-?\s*EVEN|\bBE\b", t))
    if re.search(r"\bCLOSE\s+(?:THE\s+|YOUR\s+)?(?:WORST|LOSING|LOSER|WEAKEST)|\b(?:WORST|LOSING)\s+(?:ONE\s+|TRADE\s+|ENTRY\s+)?(?:CLOSE|OUT)\b", t):
        return Update("CLOSE_WORST", symbol, then_breakeven=be)
    pct = re.search(r"\bCLOSE\s+" + NUM + r"\s*%", t)
    if pct and 0 < _f(pct.group(1)) < 100:
        return Update("CLOSE_PARTIAL", symbol, _f(pct.group(1)) / 100)
    if re.search(r"\bCLOSE\s+(?:HALF|1/2)\b|\bHALF\s+(?:CLOSE|OFF|OUT)\b|\b(?:TAKE|BOOK|SECURE)\s+(?:HALF|PARTIAL)\b|\bPARTIAL(?:S|LY)?\b", t):
        return Update("CLOSE_PARTIAL", symbol, 0.5)
    if re.search(r"BREAK\s*-?\s*EVEN|\bBE\b", t) and re.search(r"\b(?:SL|STOP|MOVE|SET|SECURE)", t):
        return Update("BREAKEVEN", symbol)
    return None


@dataclass
class Layer:
    symbol: Optional[str]
    side: Optional[str]            # None => inherit from the latest signal
    prices: List[float]
    sl: Optional[float] = None     # None => inherit from the latest signal
    tps: List[float] = field(default_factory=list)


def parse_layer(text: str) -> Optional[Layer]:
    """'layer buy xauusd 3685, 3680, 3675' -> extra entries at those prices."""
    if not text:
        return None
    t = text.upper()
    if not re.search(r"\bLAYER", t):
        return None
    sl_m = re.search(r"\b(?:SL|STOP\s*LOSS)\s*[:=@]?\s*" + NUM, t)
    tps = [_f(a or b) for a, b in re.findall(
        r"\bTP\s*(?:\d\s*)?[:=@]\s*" + NUM + r"|\bTP\d?\s+" + NUM, t)]
    body = re.sub(r"\b(?:SL|STOP\s*LOSS|TP\d?)\s*[:=@]?\s*" + NUM, " ", t)
    prices = [_f(x) for x in re.findall(r"(?<![\d.])(\d{3,}(?:[.,]\d+)?|\d+[.,]\d+)(?![\d])", body)]
    if not prices:
        return None
    side_m = re.search(r"\b(BUY|SELL)\b", t)
    return Layer(_find_symbol(t), side_m.group(1) if side_m else None, prices,
                 _f(sl_m.group(1)) if sl_m else None, tps)
