import sys, pathlib, asyncio
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import pytest
from config import load_config, parse_channels, ConfigError
from guards import BoundedSeen, ContentDedup, SignalState
from router import Router

SIG = "buy xauusd 3695-3688\nTp 3700\nTp 3706\nSl 3670"


class FakeEx:
    def __init__(self, ok=True):
        self.ok, self.calls = ok, []
    def execute(self, sig, risk=None, exp=None):
        self.calls.append(("exec", sig.symbol, sig.order_kind, sig.entry))
        return [object()] if self.ok else []
    def apply_update(self, upd, symbol):
        self.calls.append(("upd", upd.action, symbol))
    def count_ok(self, res):
        return len(res)


class Clock:
    t = 1_000_000.0
    def __call__(self):
        return self.t


def mk(ok=True):
    ex, clk = FakeEx(ok), Clock()
    cfg = load_config({"COPY_EXACT": "false"})   # safety-check mode
    return Router(ex, cfg, clk), ex, clk


def send(r, clk, text, chat=1, mid=1, reply=None, age=0):
    asyncio.run(r.process(text, chat, mid, reply, clk.t - age))


# ---- config -------------------------------------------------------------------------------------
def test_env_values_are_stripped_and_defaults():
    cfg = load_config({"SYMBOL_SUFFIX": " .m \n", "RISK_PERCENT": " 2 ", "TG_CHANNELS": " -1001234 , @sig ,, 555 ", "COPY_EXACT": "false"})
    assert cfg["suffix"] == ".m" and cfg["risk_percent"] == 2.0
    assert cfg["channels"] == [-1001234, "@sig", 555]
    assert cfg["max_open"] == 30 and cfg["dry_run"] is True and cfg["require_sl"] is True
    assert cfg["entry_tol"] == 100 and cfg["max_risk_multiple"] == 2 and cfg["layer_base_max_age_min"] == 720
    assert load_config({"DRY_RUN": " false "})["dry_run"] is False
    with pytest.raises(ConfigError):
        load_config({"MAX_LOT": "abc"})


def test_env_example_has_no_inline_comments():
    for line in (pathlib.Path(__file__).parent.parent / ".env.example").read_text().splitlines():
        if line and not line.startswith("#"):
            assert "#" not in line, line


# ---- guards ---------------------------------------------------------------------------------------
def test_seen_is_bounded_and_keyed_by_chat():
    s = BoundedSeen(3)
    assert s.add_if_new((1, 5)) and s.add_if_new((2, 5)) and not s.add_if_new((1, 5))
    for i in range(10):
        s.add_if_new((1, 100 + i))
    assert len(s) == 3


def test_same_message_id_in_two_chats_is_not_deduped():
    r, ex, clk = mk()
    send(r, clk, SIG, chat=1, mid=7)
    send(r, clk, SIG.replace("3695", "3694"), chat=2, mid=7)
    assert [c[0] for c in ex.calls].count("exec") == 2


def test_content_dedup_ttl():
    r, ex, clk = mk()
    send(r, clk, SIG, mid=1)
    send(r, clk, SIG, mid=2, chat=9)            # reposted/forwarded elsewhere
    assert len(ex.calls) == 1
    clk.t += 121
    send(r, clk, SIG, mid=3, chat=9)
    assert len(ex.calls) == 2


def test_failed_signal_can_be_retried_by_repost():
    r, ex, clk = mk(ok=False)
    send(r, clk, SIG, mid=1)
    send(r, clk, SIG, mid=2)
    assert len(ex.calls) == 2


# ---- layers / updates only on executed, fresh signals -----------------------------------------------
def test_layer_ignored_when_base_never_executed():
    r, ex, clk = mk(ok=False)
    send(r, clk, SIG, mid=1)
    send(r, clk, "layer buy xauusd 3685, 3680", mid=2)
    assert [c for c in ex.calls if c[2:3] == ("LIMIT",)] == []


def test_layer_after_executed_base_and_base_expiry():
    r, ex, clk = mk()
    send(r, clk, SIG, mid=1)
    send(r, clk, "layer buy xauusd 3685, 3680", mid=2)
    assert [c[3] for c in ex.calls if c[2] == "LIMIT"] == [3685, 3680]
    clk.t += 721 * 60
    send(r, clk, "layer buy xauusd 3675", mid=3)
    assert len([c for c in ex.calls if c[2] == "LIMIT"]) == 2


def test_layered_not_logged_when_nothing_placed(caplog):
    r, ex, clk = mk()
    send(r, clk, SIG, mid=1)
    ex.ok = False
    with caplog.at_level("INFO"):
        send(r, clk, "layer buy xauusd 3685", mid=2)
    assert "Layered" not in caplog.text and "no orders were placed" in caplog.text


def test_update_needs_recent_executed_signal():
    r, ex, clk = mk()
    send(r, clk, "move sl to breakeven now xauusd", mid=1)
    assert ex.calls == []                                   # nothing executed yet
    send(r, clk, SIG, mid=2)
    send(r, clk, "move sl to breakeven now", mid=3)
    assert ex.calls[-1] == ("upd", "BREAKEVEN", "XAUUSD")
    clk.t += 721 * 60
    n = len(ex.calls)
    send(r, clk, "close half", mid=4)
    assert len(ex.calls) == n


def test_future_tense_update_not_applied():
    r, ex, clk = mk()
    send(r, clk, SIG, mid=1)
    send(r, clk, "remember to move sl to breakeven when tp1 hits", mid=2)
    assert all(c[0] == "exec" for c in ex.calls)


def test_reply_resolution_keyed_by_chat():
    st = SignalState(1000)
    from signal_parser import Signal
    st.record_executed(1, 10, Signal("XAUUSD", "BUY"))
    st.record_executed(2, 10, Signal("EURUSD", "BUY"))
    assert st.resolve_symbol(None, 1, 10) == "XAUUSD" and st.resolve_symbol(None, 2, 10) == "EURUSD"


def test_copy_exact_is_default_and_lifts_limits():
    cfg = load_config({})
    assert cfg["copy_exact"] is True and cfg["require_sl"] is False
    assert cfg["max_layers"] > 1000 and cfg["layer_base_max_age_min"] >= 60 * 24
    assert load_config({"COPY_EXACT": "false"})["copy_exact"] is False
