"""Environment -> config dict. Pure, so it can be unit-tested without Telegram or MT5."""
import os
import re

EXIT_CONFIG = 78   # exit code for configuration errors; run.bat does not restart on it


class ConfigError(RuntimeError):
    """Bad or missing configuration: retrying will not help, so the process exits with EXIT_CONFIG."""


def _num(env, name, default, cast=float):
    raw = env.get(name)
    raw = str(default) if raw is None or raw.strip() == "" else raw.strip()
    try:
        return cast(raw)
    except ValueError:
        raise ConfigError(f"{name}={raw!r} is not a valid {cast.__name__}")


def parse_channels(raw: str) -> list:
    """'-1001234, @sig , 555' -> [-1001234, '@sig', 555]. Numeric supergroup/channel IDs need the -100 prefix."""
    out = []
    for c in (raw or "").split(","):
        c = c.strip()
        if not c:
            continue
        out.append(int(c) if re.fullmatch(r"-?\d+", c) else c)
    return out


def load_config(env=None) -> dict:
    env = os.environ if env is None else env
    flag = lambda n, d: (env.get(n) if env.get(n) is not None else d).strip().lower()
    exact = flag("COPY_EXACT", "true") != "false"
    cfg = {
        "copy_exact": exact,
        "notify": flag("NOTIFY", "true") != "false",
        "notify_chat": (env.get("NOTIFY_CHAT") or "me").strip() or "me",
        "dry_run": flag("DRY_RUN", "true") != "false",
        "require_sl": flag("REQUIRE_SL", "true") != "false",
        "use_fixed_lot": flag("USE_FIXED_LOT", "true") != "false",   # true: FIXED_LOT per order, no risk sizing
        "risk_percent": _num(env, "RISK_PERCENT", 1),
        "fixed_lot": _num(env, "FIXED_LOT", 0.01),
        "max_lot": _num(env, "MAX_LOT", 1),
        "max_open": _num(env, "MAX_OPEN_TRADES", 30, int),   # counts legs (positions + pending orders)
        "slippage": _num(env, "MAX_SLIPPAGE_POINTS", 30, int),
        "entry_tol": _num(env, "ENTRY_TOLERANCE_POINTS", 100),
        "max_risk_multiple": _num(env, "MAX_RISK_MULTIPLE", 2),
        "suffix": (env.get("SYMBOL_SUFFIX") or "").strip(),
        "layer_count": max(2, _num(env, "LAYER_COUNT", 5, int)),   # entries when a "layer" message has no prices
        "layer_risk": _num(env, "LAYER_RISK_PERCENT", 0.5),
        "max_layers": _num(env, "MAX_LAYERS", 5, int),
        "layer_expiry_h": _num(env, "LAYER_EXPIRY_HOURS", 12),
        "layer_base_max_age_min": _num(env, "LAYER_BASE_MAX_AGE_MIN", 720),
        "max_age": _num(env, "MAX_SIGNAL_AGE_SEC", 30, int),
        "dedup_ttl": _num(env, "DEDUP_TTL_SEC", 120),
        "channels": parse_channels(env.get("TG_CHANNELS", "")),
        "interactive_login": flag("TG_INTERACTIVE_LOGIN", "auto"),
    }
    if exact:
        # Do exactly what the signal says: no discretionary skips, caps or age limits. Position size still comes
        # from RISK_PERCENT / FIXED_LOT because signals don't carry a lot size.
        cfg["require_sl"] = False
        cfg["max_layers"] = 10**6
        cfg["layer_base_max_age_min"] = 60 * 24 * 30
    return cfg
