import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from types import SimpleNamespace as NS
import executor
from executor import floor_units, to_volume
from signal_parser import Signal, Update
from fakes import make_mt5, make_ex

SIX = [3710, 3715, 3720, 3730, 3740, 3750]


def run(sig, mt=None, **cfg):
    m, sent = mt or make_mt5()
    ex = make_ex(m, **cfg)
    return ex.execute(sig), sent, ex


def buy(**kw):
    d = dict(symbol="XAUUSD", side="BUY", entry=None, order_kind="MARKET", sl=3690.0, tps=[3710.0, 3720.0])
    d.update(kw)
    return Signal(**d)


def test_volume_math_no_truncation():
    assert floor_units(0.30 / 3, 0.01) == 10
    assert to_volume(10, 0.01) == 0.10
    assert to_volume(1, 0.001) == 0.001 and floor_units(0.0069, 0.001) == 6
    assert to_volume(25, 0.05) == 1.25


def test_lot_030_over_three_tps_is_010_each():
    m, sent = make_mt5(info=dict(trade_tick_value=1.0))
    ex = make_ex(m, fixed_lot=0.30)
    ex.execute(buy(sl=None, tps=[3710.0, 3720.0, 3730.0]))
    assert [s["volume"] for s in sent] == [0.10, 0.10, 0.10]


def test_volume_step_0001():
    m, sent = make_mt5(info=dict(volume_step=0.001, volume_min=0.001))
    ex = make_ex(m, fixed_lot=0.003)
    ex.execute(buy(sl=None, tps=[3710.0, 3720.0, 3730.0]))
    assert [s["volume"] for s in sent] == [0.001] * 3


def test_pending_placed_retcode_is_success_and_market_done():
    m, sent = make_mt5()
    ex = make_ex(m)
    res = ex.execute(Signal("XAUUSD", "BUY", 3690.0, "LIMIT", 3680.0, [3710.0]))
    assert sent[0]["action"] == 5 and ex.count_ok(res) == 1      # 10008 accepted for pending
    m2, _ = make_mt5(pending_ret=10009, ret=10008)               # DONE for market only; PLACED not ok there
    ex2 = make_ex(m2)
    res = ex2.execute(buy())
    assert all(ex2._ok(r, pending=False) is False for r in res)


def test_failed_order_logs_comment(caplog):
    m, _ = make_mt5(ret=10016)
    ex = make_ex(m)
    with caplog.at_level("INFO"):
        ex.execute(buy())
    assert "fake" in caplog.text and "FAIL" in caplog.text


def test_orders_are_tagged_with_signal_id():
    _, sent, _ = run(buy())
    tags = {s["comment"] for s in sent}
    assert len(tags) == 1 and tags.pop().startswith("tg-")


def test_filling_mode_follows_symbol():
    assert run(buy(), make_mt5(filling_mode=2))[1][0]["type_filling"] == 1        # IOC
    assert run(buy(), make_mt5(filling_mode=1))[1][0]["type_filling"] == 0        # FOK only
    assert run(buy(), make_mt5(filling_mode=0))[1][0]["type_filling"] == 2        # RETURN


def test_none_tick_and_info_do_not_crash():
    assert run(buy(), make_mt5(tick=False))[0] == []
    m, _ = make_mt5()
    m.symbol_info = lambda s: None
    assert make_ex(m).execute(buy()) == []


def test_algo_trading_disabled_blocks():
    m, sent = make_mt5()
    m.terminal_info = lambda: NS(connected=True, trade_allowed=False)
    assert make_ex(m).execute(buy()) == [] and sent == []


def test_max_open_counts_pending_orders_and_new_legs_and_only_magic():
    mine = NS(magic=executor.MAGIC, symbol='XAUUSD')
    other = NS(magic=1, symbol='XAUUSD')
    m, sent = make_mt5(positions=[mine] * 3 + [other] * 50, orders=[mine] * 2 + [other] * 9)
    assert make_ex(m, max_open=6).execute(buy()) == []     # 5 existing + 2 new > 6
    assert sent == []
    m, sent = make_mt5(positions=[mine] * 3 + [other] * 50, orders=[mine] * 2)
    assert len(make_ex(m, max_open=7).execute(buy())) == 2


def test_prices_rounded_and_sl_side_validated_against_market():
    _, sent, _ = run(buy(sl=3690.004, tps=[3710.123]), make_mt5(info=dict(digits=2)))
    assert sent[0]["sl"] == 3690.0 and sent[0]["tp"] == 3710.12
    assert run(buy(sl=3800.0))[0] == []                    # market BUY with SL above price
    res, sent, _ = run(buy(tps=[3600.0, 3710.0]))          # first TP already behind price -> dropped
    assert [s["tp"] for s in sent] == [3710.0]
    assert run(buy(tps=[3600.0]))[0] == []


def test_stops_level_enforced():
    m, sent = make_mt5(info=dict(trade_stops_level=500))   # 5.00 price units
    assert make_ex(m).execute(buy(sl=3703.0)) == [] and sent == []


def test_entry_tolerance_includes_spread():
    # zone 3700, market 3705.3: 5.3 away. default tol 100pts=1.0 + spread -> skip; env 600 pts -> trade
    sig = buy(entry=3700.0, order_kind="MARKET", sl=3680.0, tps=[3720.0])
    assert run(sig)[0] == []
    assert len(run(sig, entry_tol=600)[0]) == 1
    # the zone edge 3706.0: market 3705.3 is inside
    assert len(run(buy(entry=3706.0, tps=[3720.0]))[0]) == 1


def test_min_lot_risk_guard():
    # balance 10000 @1% = 100 target; sl 50 away, tick_value 1/0.01 tick -> loss/lot = 5000; lot=0.02 -> min lot ok.
    m, sent = make_mt5(balance=100.0, info=dict(trade_tick_value=1.0))    # target risk 1.0, min lot risks 50
    assert make_ex(m).execute(buy(sl=3655.3, tps=[3750.0])) == [] and sent == []
    m, sent = make_mt5(balance=100.0)
    assert len(make_ex(m, max_risk_multiple=100).execute(buy(sl=3655.3, tps=[3750.0]))) == 1


def test_netting_account_refused(monkeypatch):
    import os
    m, _ = make_mt5()
    m.account_info = lambda: NS(balance=1, login=7, margin_mode=0)
    m.initialize = lambda **k: True
    for k in ("MT5_LOGIN", "MT5_PASSWORD", "MT5_SERVER"):
        monkeypatch.setenv(k, "1")
    executor.mt5 = m
    ex = executor.Executor.__new__(executor.Executor)
    import pytest
    with pytest.raises(executor.ConfigError, match="hedging"):
        ex._connect()


def test_single_worker_pool_serialises():
    import threading, time
    ex = executor.Executor({"dry_run": True})
    seen, cur, peak = set(), [0], [0]
    def job():
        cur[0] += 1; peak[0] = max(peak[0], cur[0]); seen.add(threading.get_ident()); time.sleep(0.02); cur[0] -= 1
    list(f.result() for f in [ex.pool.submit(job) for _ in range(5)])
    assert len(seen) == 1 and peak[0] == 1


def test_connection_check_is_rate_limited():
    m, _ = make_mt5()
    calls = []
    m.terminal_info = lambda: (calls.append(1), NS(connected=True, trade_allowed=True))[1]
    ex = make_ex(m)
    for _ in range(4):
        ex.execute(buy())
    assert len(calls) == 1


# ---- CLOSE_WORST grouping -------------------------------------------------------------------------
def pos(ticket, comment, open_, profit, vol=0.01):
    return NS(ticket=ticket, volume=vol, tp=3750, sl=3670.0, price_open=open_, type=0, magic=executor.MAGIC,
              symbol="XAUUSD", profit=profit, comment=comment)


def test_close_worst_groups_market_legs_by_tag_not_exact_price():
    # one market signal whose legs filled at 3695.0 / 3695.1 / 3695.2, plus a layer at 3688
    ps = [pos(1, "tg-100", 3695.0, 5), pos(2, "tg-100", 3695.1, 5), pos(3, "tg-100", 3695.2, 5),
          pos(4, "tg-200", 3688.0, -9), pos(5, "tg-200", 3688.0, -9)]
    m, sent = make_mt5(positions=ps)
    make_ex(m).apply_update(Update("CLOSE_WORST"), "XAUUSD")
    assert sorted(s["position"] for s in sent) == [4, 5]


def test_close_worst_single_tagged_entry_refused_even_with_scattered_fills():
    ps = [pos(1, "tg-100", 3695.0, -5), pos(2, "tg-100", 3695.4, -5), pos(3, "tg-100", 3696.0, -5)]
    m, sent = make_mt5(positions=ps)
    make_ex(m).apply_update(Update("CLOSE_WORST"), "XAUUSD")
    assert sent == []


def test_close_worst_untagged_clusters_by_tolerance():
    ps = [pos(1, "", 3695.00, 5), pos(2, "", 3695.03, 5), pos(3, "", 3688.0, -9)]
    m, sent = make_mt5(positions=ps)
    make_ex(m).apply_update(Update("CLOSE_WORST"), "XAUUSD")
    assert [s["position"] for s in sent] == [3]
    ps = [pos(1, "", 3695.00, -5), pos(2, "", 3695.03, -5)]      # one cluster only -> refuse
    m, sent = make_mt5(positions=ps)
    make_ex(m).apply_update(Update("CLOSE_WORST"), "XAUUSD")
    assert sent == []


def test_copy_exact_sends_everything_as_signalled():
    # price (3705.3) is far outside the 3600-3601 "zone", SL is on the wrong side, TP 3700 is already
    # behind price, and 6 TPs on a tiny lot: safety mode skips/drops all of this, exact mode sends it all.
    sig = buy(entry=3600.0, entry2=3601.0, sl=3800.0, tps=[3700.0] + [3710.0, 3715.0, 3720.0, 3730.0, 3740.0])
    res, sent, _ = run(sig, copy_exact=True, max_open=1)
    assert len(sent) == 6 and sorted(s["tp"] for s in sent) == sorted(sig.tps)
    assert all(s["sl"] == 3800.0 for s in sent)
    res2, sent2, _ = run(sig)          # safety mode, same signal
    assert sent2 == []


def test_fixed_lot_is_volume_of_each_order():
    res, sent, _ = run(buy(tps=[float(x) for x in SIX]), use_fixed_lot=True, fixed_lot=0.01, risk_percent=50.0)
    assert len(sent) == 6 and all(s["volume"] == 0.01 for s in sent)       # risk % ignored
    res, sent, _ = run(buy(tps=[]), use_fixed_lot=True, fixed_lot=0.01)
    assert len(sent) == 1 and sent[0]["volume"] == 0.01 and sent[0]["tp"] == 0.0
    res, sent, _ = run(buy(), use_fixed_lot=True, fixed_lot=0.03)
    assert [s["volume"] for s in sent] == [0.03, 0.03]


def test_default_config_uses_fixed_001():
    from config import load_config
    c = load_config({})
    assert c["use_fixed_lot"] is True and c["fixed_lot"] == 0.01
