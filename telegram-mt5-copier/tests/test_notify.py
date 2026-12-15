import asyncio, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from types import SimpleNamespace as NS
from config import load_config
from router import Router
from signal_parser import Signal
import notify as n

SIG = Signal("XAUUSD", "BUY", 3695.0, "MARKET", 3670.0, [3700.0, 3706.0], entry2=3688.0)
ok = lambda rs: sum(1 for r in rs if r.retcode in (10008, 10009))
R = lambda code, c="": NS(retcode=code, comment=c)


def test_formats():
    t = n.fmt_signal(SIG, [R(10009), R(10009)], ok, False, "0.01 per order")
    assert "TRADE PLACED" in t and "BUY XAUUSD" in t and "3695-3688" in t and "2/2" in t and "TP 3700, 3706" in t
    t = n.fmt_signal(SIG, [R(10009), R(10016, "Invalid stops")], ok, False, "x")
    assert "PARTLY PLACED" in t and "Invalid stops" in t
    t = n.fmt_signal(SIG, [R(10016, "No money")], ok, False, "x")
    assert "REJECTED" in t and "No money" in t
    assert "NOT TRADED" in n.fmt_signal(SIG, [], ok, False, "x")
    assert n.fmt_signal(SIG, [], ok, True, "x").startswith("DRY RUN")
    assert "limit @ 3800" in n.fmt_signal(Signal("XAUUSD", "SELL", 3800.0, "LIMIT", 3840.0, [3780.0]), [R(10008)], ok, False, "x")


class Ex:
    dry = False
    def execute(self, sig, risk=None, exp=None): return [R(10009)]
    def apply_update(self, u, s): pass
    def count_ok(self, rs): return sum(1 for r in rs if r.retcode == 10009)


def run(notify, **cfgenv):
    cfg = load_config({"COPY_EXACT": "false", **cfgenv})
    r = Router(Ex(), cfg, notify=notify)
    asyncio.run(r.process("buy xauusd 3695-3688\nTp 3700\nSl 3670", 1, 1, None, r.clock()))
    return r


def test_router_sends_alert_after_trade():
    got = []
    async def nf(t): got.append(t)
    run(nf)
    assert len(got) == 1 and "TRADE PLACED" in got[0]


def test_alert_failure_never_breaks_trading():
    async def boom(t): raise RuntimeError("telegram down")
    r = run(boom)
    assert r.state.has_recent("XAUUSD")        # the trade was still recorded


def test_notify_can_be_switched_off():
    got = []
    async def nf(t): got.append(t)
    run(nf, NOTIFY="false")
    assert got == []
