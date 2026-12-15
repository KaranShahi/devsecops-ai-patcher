import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
import pytest
from signal_parser import parse_signal, parse_update, parse_layer


def test_pending_keyword_anywhere():
    s = parse_signal("buy xauusd limit 3690 sl 3680")
    assert (s.order_kind, s.entry, s.sl) == ("LIMIT", 3690, 3680)
    s = parse_signal("sell xauusd stop 3600 sl 3650")
    assert (s.order_kind, s.entry, s.side) == ("STOP", 3600, "SELL")
    s = parse_signal("xauusd sell limit 3800 sl 3840 tp 3700")
    assert (s.order_kind, s.entry) == ("LIMIT", 3800)
    assert parse_signal("buy xauusd limit sl 3680 tp 3700") is None     # pending, no price
    assert parse_signal("buy xauusd limit stop 3690 sl 3680") is None   # contradictory


def test_stop_loss_words_are_not_a_stop_order():
    s = parse_signal("buy xauusd 3695 stop loss 3680 take profit 3700")
    assert (s.order_kind, s.sl, s.tps) == ("MARKET", 3680, [3700])


@pytest.mark.parametrize("msg", [
    "TP1 hit buy xauusd +30 pips",
    "Gold is going to buy the dip, tp 3700 sl 3600",
    "we will close half of gold buy at tp",
    "cancel buy xauusd 3695",
    "buy xauusd 3695 sl 3680 tp 3700 cancelled",
    "buy xauusd running 40 pips profit sl 3680",
    "buy xauusd target reached tp 3700 sl 3680",
    "buy xauusd 3695 booked, sl 3680 tp 3700",
    "buy xauusd tp 3700",                  # no SL
    "buy xauusd sl 3680",                  # SL but no TP, no entry, no NOW
])
def test_chatter_is_not_a_signal(msg):
    assert parse_signal(msg) is None


def test_require_sl_can_be_disabled():
    assert parse_signal("buy xauusd now tp 3700") is None
    s = parse_signal("buy xauusd now tp 3700", require_sl=False)
    assert s.sl is None and s.tps == [3700]


def test_require_sl_env(monkeypatch):
    monkeypatch.setenv("REQUIRE_SL", "false")
    assert parse_signal("buy xauusd 3695 tp 3700") is not None


def test_users_real_formats_still_work():
    s = parse_signal("buy xauusd 3695-3688\n\nTp 3700\nTp 3706\nTp 3719\nTp 3734\nTp 3750\nTp 3770\n\nSl 3670")
    assert (s.entry, s.entry2, s.sl, len(s.tps)) == (3695, 3688, 3670, 6)
    s = parse_signal("sell limit xauusd 3800\n\nTp 3780\nTp 3750\nTp 3730\nTp 3700\nTp 3650\n\nSl 3840")
    assert (s.order_kind, s.entry, s.sl, len(s.tps)) == ("LIMIT", 3800, 3840, 5)


def test_digit_symbols_and_suffixes_and_formats():
    s = parse_signal("sell nas100 18000 sl 18100 tp 17900")
    assert (s.symbol, s.entry) == ("NAS100", 18000)
    s = parse_signal("buy us30 39000 sl 38900 tp 39100")
    assert (s.symbol, s.entry) == ("US30", 39000)
    s = parse_signal("buy EURUSD.m 1.1000 sl 1.0950 tp 1.1100")
    assert (s.symbol, s.entry) == ("EURUSD", 1.1)
    s = parse_signal("buy gold 3,695 sl 3,680 tp 3,700")
    assert (s.entry, s.sl, s.tps) == (3695, 3680, [3700])
    s = parse_signal("buy xauusd 3695 sl 3680\nTP: 3700/3710/3720")
    assert s.tps == [3700, 3710, 3720]


def test_updates_ignore_future_and_conditional_wording():
    assert parse_update("remember to move sl to breakeven when tp1 hits") is None
    assert parse_update("if price drops close half") is None
    assert parse_update("once tp2 is hit we will set BE") is None
    assert parse_update("move sl to breakeven now").action == "BREAKEVEN"


def test_layer_still_parses_with_new_number_regex():
    assert parse_layer("Layer buy xauusd 3685, 3680, 3675").prices == [3685, 3680, 3675]
    assert parse_layer("layer 3685 sl 3670 tp 3700/3710").tps == [3700, 3710]
