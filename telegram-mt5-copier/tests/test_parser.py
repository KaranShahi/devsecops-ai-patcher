import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from signal_parser import parse_signal


def test_gold_market_multi_tp():
    s = parse_signal("GOLD BUY NOW\nSL: 2640\nTP1: 2660\nTP2: 2680")
    assert (s.symbol, s.side, s.order_kind, s.sl, s.tps) == ("XAUUSD", "BUY", "MARKET", 2640, [2660, 2680])


def test_forex_limit_with_entry():
    s = parse_signal("EURUSD SELL LIMIT @ 1.1050 SL 1.1100 TP 1.0950")
    assert s.order_kind == "LIMIT" and s.entry == 1.105 and s.sl == 1.11 and s.tps == [1.095]


def test_rejects_wrong_side_sl():
    assert parse_signal("EURUSD BUY @ 1.1000 SL 1.1050 TP 1.1100") is None


def test_ignores_chatter():
    assert parse_signal("Good morning team, big week ahead!") is None
    assert parse_signal("EURUSD looks bullish today") is None
