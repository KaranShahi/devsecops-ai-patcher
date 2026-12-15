import asyncio, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from config import load_config
from router import Router
from signal_parser import parse_layer, parse_signal
from fakes import make_mt5, make_ex

POST = pathlib.Path("/tmp/claude-0/s/024027060680/scratchpad/post.txt")
SIGNAL = "Sell xauusd 3659-3667\n\nTp 3655\nTp 3650\nSl 3680"


def test_teaching_post_is_not_a_layer_command():
    text = ("UNDERSTANDING LAYERING & CLOSING WORST ENTRIES\n" + "Layering means splitting your lot. " * 8 +
            "\nSELL XAUUSD 3666-3682\n• 3666 - 0.02 lots\n• 3670 - 0.02 lots\nSL: 3690\nLayer sensibly throughout the zone.")
    assert len(text) > 250 and parse_layer(text) is None
    if POST.exists():
        assert parse_layer(POST.read_text()) is None


def test_layer_variants():
    l = parse_layer("layer sensibly please lads")
    assert l is not None and l.prices == []
    assert parse_layer("Layer sell 3670, 3675").prices == [3670.0, 3675.0]
    assert parse_layer("dont layer yet") is None and parse_layer("no more layering today") is None
    assert parse_layer("layer " + " ".join(str(3600 + i) for i in range(13))) is None


class FakeEx:
    dry = False
    def __init__(self): self.calls = []
    def execute(self, sig, risk=None, exp=None, force_passive=False):
        self.calls.append((sig.side, sig.entry, sig.order_kind, sig.sl, tuple(sig.tps), force_passive))
        class R(list): tag = "tg-1"
        return R([object()])
    def count_ok(self, rs): return len(rs)
    def apply_update(self, *a): pass


def mk(**env):
    cfg = load_config(env)
    clk = type("C", (), {"t": 1_000_000.0, "__call__": lambda s: s.t})()
    return Router(FakeEx(), cfg, clk), clk


def send(r, clk, text, mid):
    asyncio.run(r.process(text, 1, mid, None, clk.t))


def test_bare_layer_message_spreads_entries_across_the_signals_zone():
    r, clk = mk()
    send(r, clk, SIGNAL, 1)
    send(r, clk, "layer sensibly please lads", 2)
    layers = r.ex.calls[1:]
    assert [c[1] for c in layers] == [3659.0, 3661.0, 3663.0, 3665.0, 3667.0]
    assert all(c[0] == "SELL" and c[2] == "LIMIT" and c[3] == 3680.0 and c[4] == (3655.0, 3650.0) and c[5] for c in layers)


def test_layer_count_is_configurable_and_no_zone_means_ignored():
    r, clk = mk(LAYER_COUNT="3")
    send(r, clk, SIGNAL, 1); send(r, clk, "layer sensibly", 2)
    assert [c[1] for c in r.ex.calls[1:]] == [3659.0, 3663.0, 3667.0]
    r, clk = mk()
    send(r, clk, "sell limit xauusd 3800\nTp 3780\nSl 3840", 1)
    n = len(r.ex.calls); send(r, clk, "layer sensibly", 2)
    assert len(r.ex.calls) == n


def test_junk_numbers_in_an_explicit_layer_message_are_dropped():
    r, clk = mk()
    send(r, clk, SIGNAL, 1); send(r, clk, "layer sell 3670, 0.02", 2)
    assert [c[1] for c in r.ex.calls[1:]] == [3670.0]


def test_executor_skips_layers_the_market_has_already_passed():
    m, sent = make_mt5(bid=3662.0, ask=3662.3)
    ex = make_ex(m, copy_exact=True, use_fixed_lot=True, fixed_lot=0.01, max_lot=1.0, max_open=30, slippage=30)
    from signal_parser import Signal
    placed = []
    for px in (3659.0, 3661.0, 3663.0, 3665.0, 3667.0):
        ex.execute(Signal("XAUUSD", "SELL", px, "LIMIT", 3680.0, [3655.0]), None, None, force_passive=True)
    assert sorted(s["price"] for s in sent) == [3663.0, 3665.0, 3667.0]    # 3659/3661 are at/under the bid
