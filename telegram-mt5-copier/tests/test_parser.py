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


def test_range_entry_six_tps():
    s = parse_signal("buy xauusd 3695-3688\n\nTp 3700\nTp 3706\nTp 3719\nTp 3734\nTp 3750\nTp 3770\n\nSl 3670")
    assert (s.symbol, s.side, s.order_kind) == ("XAUUSD", "BUY", "MARKET")
    assert (s.entry, s.entry2, s.sl) == (3695, 3688, 3670)
    assert s.tps == [3700, 3706, 3719, 3734, 3750, 3770]


from signal_parser import parse_update


def test_updates():
    assert parse_update("Move SL to breakeven").action == "BREAKEVEN"
    assert parse_update("XAUUSD move sl to BE").symbol == "XAUUSD"
    assert parse_update("Set break-even now").action == "BREAKEVEN"
    u = parse_update("Close half")
    assert (u.action, u.fraction) == ("CLOSE_PARTIAL", 0.5)
    assert parse_update("take partial profits on gold").symbol == "XAUUSD"
    assert parse_update("close 30%").fraction == 0.3


def test_updates_ignore_chatter_and_signals():
    assert parse_update("This is going to be a great week") is None
    assert parse_update("Tp1 hit, nice one") is None
    assert parse_update("buy xauusd 3695-3688 Tp 3700 Sl 3670") is None


from signal_parser import parse_layer


def test_layer_prices_and_not_a_signal():
    msg = "Layer buy xauusd 3685, 3680, 3675"
    l = parse_layer(msg)
    assert (l.symbol, l.side, l.prices, l.sl) == ("XAUUSD", "BUY", [3685, 3680, 3675], None)
    assert parse_signal(msg) is None          # must never open a market trade
    assert parse_layer("layer 3685 3680 sl 3670 tp 3700").sl == 3670
    assert parse_layer("layer 3685 sl 3670 tp 3700").prices == [3685]
    assert parse_layer("great week ahead") is None


def test_sell_limit_multi_tp():
    s = parse_signal("sell limit xauusd 3800\n\nTp 3780\nTp 3750\nTp 3730\nTp 3700\nTp 3650\n\nSl 3840")
    assert (s.symbol, s.side, s.order_kind, s.entry, s.sl) == ("XAUUSD", "SELL", "LIMIT", 3800, 3840)
    assert s.tps == [3780, 3750, 3730, 3700, 3650]
