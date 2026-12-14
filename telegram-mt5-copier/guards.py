"""Small in-memory state used by the message router: de-duplication and 'what did we really execute'."""
import hashlib
import time
from collections import OrderedDict


class BoundedSeen:
    """Set of keys that forgets the oldest once `maxlen` is exceeded."""
    def __init__(self, maxlen=5000):
        self.maxlen, self._d = maxlen, OrderedDict()

    def add_if_new(self, key) -> bool:
        if key in self._d:
            return False
        self._d[key] = True
        while len(self._d) > self.maxlen:
            self._d.popitem(last=False)
        return True

    def __len__(self):
        return len(self._d)


class ContentDedup:
    """Same signal content within `ttl` seconds (forwarded / reposted) is only acted on once."""
    def __init__(self, ttl=120.0, clock=time.time, maxlen=1000):
        self.ttl, self.clock, self.maxlen, self._d = ttl, clock, maxlen, OrderedDict()

    @staticmethod
    def key(*parts) -> str:
        return hashlib.sha1(repr(parts).encode()).hexdigest()

    def claim(self, key) -> bool:
        """True if this content is new (and is now claimed); False for a duplicate."""
        now = self.clock()
        for k in [k for k, ts in self._d.items() if now - ts > self.ttl]:
            del self._d[k]
        if key in self._d:
            return False
        self._d[key] = now
        while len(self._d) > self.maxlen:
            self._d.popitem(last=False)
        return True

    def release(self, key):
        self._d.pop(key, None)


class SignalState:
    """Remembers signals that were *actually executed* (at least one order placed), for layers/updates."""
    def __init__(self, max_age_s: float, clock=time.time, maxlen=2000):
        self.max_age, self.clock, self.maxlen = max_age_s, clock, maxlen
        self.base = {}                       # symbol -> (Signal, ts)
        self.sym_by_msg = OrderedDict()      # (chat_id, msg_id) -> symbol
        self.last_symbol = None

    def record_executed(self, chat_id, msg_id, sig):
        self.base[sig.symbol] = (sig, self.clock())
        self.sym_by_msg[(chat_id, msg_id)] = self.last_symbol = sig.symbol
        while len(self.sym_by_msg) > self.maxlen:
            self.sym_by_msg.popitem(last=False)

    def base_for(self, symbol):
        item = self.base.get(symbol)
        if item and self.clock() - item[1] <= self.max_age:
            return item[0]
        return None

    def resolve_symbol(self, explicit, chat_id, reply_to):
        return explicit or self.sym_by_msg.get((chat_id, reply_to)) or self.last_symbol

    def has_recent(self, symbol) -> bool:
        return symbol is not None and self.base_for(symbol) is not None
