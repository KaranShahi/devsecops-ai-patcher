"""Turn a free-text Telegram signal into a structured Signal. Pure Python, no deps."""
import os
import re
from dataclasses import dataclass, field
from typing import List, Optional

ALIASES = {"GOLD": "XAUUSD", "XAU": "XAUUSD", "SILVER": "XAGUSD", "XAG": "XAGUSD",
           "US30": "US30", "DOW": "US30", "NAS100": "NAS100", "NASDAQ": "NAS100",
           "BTC": "BTCUSD", "ETH": "ETHUSD", "OIL": "USOIL", "WTI": "USOIL"}
FOREX = {a + b for a in ("EUR", "GBP", "AUD", "NZD", "USD", "CAD", "CHF", "JPY")
         for b in ("EUR", "GBP", "AUD", "NZD", "USD", "CAD", "CHF", "JPY") if a != b}
NUMC = r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:[.,]\d+)?"   # 3,695 | 3695 | 1.1050 | 1,1050
NUM = "(" + NUMC + ")"
NUMLIST = "(?:" + NUMC + r")(?:\s*[/|]\s*(?:" + NUMC + "))*"          # 3700/3710/3720
# words that mean the message is commentary on an existing trade, never a new signal
CHATTER = re.compile(r"\b(?:HITS?|CANCEL(?:L?ED)?|CLOSE[DS]?|TARGETS?\s+REACHED|PROFITS?|PIPS?|BOOKED|RUNNING|DONE)\b")
_ENTRY_WORDS = re.compile(r"[^A-Z0-9]*(?:LIMIT|STOP|NOW|AT|ZONE|ENTRY|PRICE)\b")
_GAP = re.compile(r"[^A-Z0-9]*")
_SUFFIX_CHARS = 3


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
    if re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?", s):
        return float(s.replace(",", ""))      # thousands separator
    return float(s.replace(",", "."))         # decimal comma


def _canon(tok: str) -> Optional[str]:
    if tok in FOREX or tok in _CANON:
        return tok
    if tok in ALIASES:
        return ALIASES[tok]
    if re.fullmatch(r"[A-Z]{6}", tok) and tok[:3] in {x[:3] for x in FOREX}:
        return tok
    # broker suffix glued on without a dot, e.g. EURUSDM / XAUUSDPRO
    if len(tok) > 6 and tok[:6].isalpha() and len(tok) - 6 <= _SUFFIX_CHARS and (tok[:6] in FOREX or tok[:6] in _CANON):
        return tok[:6]
    return None


_CANON = set(ALIASES.values())


def _symbol_tokens(up: str):
    """[(canonical, start, end)] for every symbol-looking token; handles NAS100, EURUSD.m, GOLD."""
    out = []
    for m in re.finditer(r"[A-Z0-9]{3,10}(?:\.[A-Z]{1,4})?", up):
        tok = m.group(0).split(".")[0]
        c = _canon(tok)
        if c:
            out.append((c, m.start(), m.end()))
    return out


def _find_symbol(text: str) -> Optional[str]:
    toks = _symbol_tokens(text.upper())
    return toks[0][0] if toks else None


def _parse_sl(t: str) -> Optional[float]:
    m = re.search(r"\b(?:SL|STOP\s*-?\s*LOSS)\s*[:=@]?\s*" + NUM, t)
    return _f(m.group(1)) if m else None


def _parse_tps(t: str) -> List[float]:
    out = []
    for m in re.finditer(r"\b(?:TP|TAKE\s*-?\s*PROFIT)\s*(?:\d\s*)?[:=@]\s*(" + NUMLIST + r")"
                         r"|\b(?:TP|TAKE\s*-?\s*PROFIT)\d?\s+(" + NUMLIST + r")", t):
        out += [_f(x) for x in re.findall(NUMC, m.group(1) or m.group(2))]
    return out


def _normalise(text: str) -> str:
    t = text.upper()
    t = re.sub(r"\bSTOP\s*-?\s*LOSS\b", "SL", t)        # so 'STOP LOSS' is not read as a STOP order
    t = re.sub(r"\bTAKE\s*-?\s*PROFITS?\b", "TP", t)   # so 'TAKE PROFIT' is not read as chatter about profit
    return t


def parse_signal(text: str, require_sl: Optional[bool] = None) -> Optional[Signal]:
    """Return a Signal, or None if the message isn't a complete, sane signal.

    A new signal needs: BUY/SELL right next to a symbol, a stop loss (unless require_sl is False /
    REQUIRE_SL=false), and at least one TP or an explicit entry price or NOW. Messages that talk about
    results or cancellations (hit, cancel, closed, pips, ...) are never signals."""
    if not text:
        return None
    if require_sl is None:
        require_sl = os.environ.get("REQUIRE_SL", "true").strip().lower() != "false"
    t = _normalise(text)
    if re.search(r"\bLAYER", t) or CHATTER.search(t):
        return None  # layering is parse_layer's job; results/cancellations are not signals
    side_m = re.search(r"\b(BUY|SELL)\b", t)
    if not side_m:
        return None
    side = side_m.group(1)
    toks = _symbol_tokens(t)
    starts = {s: (c, e) for c, s, e in toks}
    ends = {e: c for c, s, e in toks}
    # walk forward from the side word over entry keywords / the symbol / an entry price
    pos, symbol = side_m.end(), None
    while True:
        gap = _GAP.match(t, pos).end()
        if gap in starts:
            symbol = symbol or starts[gap][0]
            pos = starts[gap][1]
            continue
        k = _ENTRY_WORDS.match(t, pos)
        if k:
            pos = k.end()
            continue
        break
    if symbol is None:                                # symbol written before the side: 'XAUUSD BUY ...'
        before = t[:side_m.start()]
        q = len(re.sub(r"[^A-Z0-9]*$", "", before))
        if q in ends:
            symbol = ends[q]
    if symbol is None:
        return None
    has_limit, has_stop = bool(re.search(r"\bLIMIT\b", t)), bool(re.search(r"\bSTOP\b", t))
    if has_limit and has_stop:
        return None
    kind = "LIMIT" if has_limit else "STOP" if has_stop else "MARKET"

    entry = entry2 = None
    m = re.compile(r"[^A-Z0-9]*" + NUM).match(t, pos) \
        or re.search(r"(?:ENTRY|PRICE|@)\s*[:=]?\s*" + NUM, t)
    if m:
        entry = _f(m.group(1))
        r = re.match(r"\s*(?:-|–|—|TO)\s*" + NUM, t[m.end():])
        if r:
            entry2 = _f(r.group(1))
    sl = _parse_sl(t)
    tps = _parse_tps(t)
    now = bool(re.search(r"\bNOW\b", t))

    if entry is None and kind != "MARKET":
        return None  # pending order without a price is unusable
    if require_sl and sl is None:
        return None
    if not (tps or entry is not None or now):
        return None
    # sanity: SL/TP must be on the correct side of entry (when entry known)
    if entry is not None:
        ends_ = [entry] + ([entry2] if entry2 is not None else [])
        lo, hi = min(ends_), max(ends_)  # BUY: SL below lowest entry, TPs above highest; SELL mirrored
        if sl is not None and ((side == "BUY" and sl >= lo) or (side == "SELL" and sl <= hi)):
            return None
        if any((side == "BUY" and tp <= hi) or (side == "SELL" and tp >= lo) for tp in tps):
            return None
    return Signal(symbol, side, entry, kind, sl, tps, entry2=entry2)


# future / conditional wording: such messages describe what will happen, they are not commands
FUTURE = re.compile(r"\b(?:IF|WHEN|WHENEVER|ONCE|WILL|AFTER|BEFORE|UNTIL|REMEMBER|SHOULD|WOULD|COULD|LATER|UNLESS)\b|'LL\b|\bGOING\s+TO\b")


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
    if FUTURE.search(t):
        return None  # 'remember to move SL to BE when TP1 hits' is a plan, not an instruction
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
    # A layer *instruction* is short. Long messages that merely talk about layering (lessons, explanations) are not.
    if len(text) > 250 or re.search(r"\b(?:DON'?T|DONT|DO NOT|NEVER|NO MORE|NO NEED|NO LAYER|NOT LAYER|STOP LAYER|WITHOUT LAYER)", t.replace("\u2019", "'")):
        return None
    t = _normalise(text)
    sl, tps = _parse_sl(t), _parse_tps(t)
    body = re.sub(r"\b(?:SL|TP\d?)\s*[:=@]?\s*" + NUMLIST, " ", t)
    prices = [_f(x) for x in re.findall(r"(?<![\d.])(\d{3,}(?:[.,]\d+)?|\d+[.,]\d+)(?![\d])", body)]
    if len(prices) > 12:
        return None
    # no prices ("layer sensibly please lads") => the router layers across the latest signal's zone
    side_m = re.search(r"\b(BUY|SELL)\b", t)
    return Layer(_find_symbol(t), side_m.group(1) if side_m else None, prices,
                 sl, tps)
