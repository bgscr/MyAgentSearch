"""Project the SZSE public quote shown for 000001, including its post-close columns.

The exchange publishes the formatter and the field labels at
https://res.szse.cn/modules/marketdata/trend/js/trend.min.js and
https://res.szse.cn/modules/marketdata/trend/template/trendRightDetailTmp.htm.
Volume units here are the exchange display's lots, including in the unscaled response.
"""

import json
import re
from datetime import datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal
from urllib.request import HTTPRedirectHandler, build_opener

_SOURCE = "https://www.szse.cn/market/trend/index.html?code=000001"
_URL = "https://www.szse.cn/api/market/ssjjhq/getTimeData?marketId=1&code=000001"
_FIELDS = {
    "price": ("now", "CNY/share", "元"),
    "previous_close": ("close", "CNY/share", "元"),
    "change": ("delta", "CNY/share", "元"),
    "percent": ("deltaPercent", "percentage_point", "%"),
    "volume": ("volume", "lot", "手"),
    "amount": ("amount", "CNY", "元"),
    "post_close_volume": ("volumeAhT", "lot", "手"),
    "post_close_amount": ("amountAhT", "CNY", "元"),
}


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _display(raw, raw_unit, unit):
    if raw is None:
        return None, unit, 0 if raw_unit == "lot" else 2
    if raw_unit in {"CNY/share", "percentage_point"} and isinstance(raw, str):
        # For a price supplied as a string, the SZSE template prints it verbatim.
        if not re.fullmatch(r"-?[0-9]{1,16}(?:\.[0-9]{1,10})?", raw):
            raise ValueError("Invalid SZSE price field")
        return raw, unit, len(raw.partition(".")[2])
    if type(raw) not in (float, int) or not -(10**21) < raw < 10**21:
        raise ValueError("Invalid SZSE numeric field")
    divisor = 1
    if raw_unit in {"lot", "CNY"}:
        if raw < 0:
            raise ValueError("Negative SZSE quantity")
        if raw >= 100_000_000:
            divisor, unit = 100_000_000, "亿" + unit
        elif raw >= 10_000:
            divisor, unit = 10_000, "万" + unit
        elif raw_unit == "lot":
            display = format(Decimal(str(raw)).normalize(), "f")
            return display, unit, len(display.partition(".")[2])
    # The page scales a JavaScript Number, then formats it with toFixed(2).
    rounded = Decimal.from_float(raw / divisor).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return str(rounded), unit, 2


def _project(payload):
    if not isinstance(payload, dict) or payload.get("code") != "0":
        raise ValueError("SZSE quote request did not succeed")
    data = payload.get("data")
    if not isinstance(data, dict) or (
        data.get("code") != "000001" or data.get("name") != "平安银行"
        or type(data.get("groupId")) is not int or data["groupId"] != 1
    ):
        raise ValueError("SZSE returned a different security")
    stamp = data.get("marketTime")
    if not isinstance(stamp, str) or not re.fullmatch(
        r"[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}", stamp
    ):
        raise ValueError("Invalid SZSE market timestamp")
    market_time = datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S").replace(
        tzinfo=timezone(timedelta(hours=8))
    )
    fields = {}
    for name, (key, raw_unit, unit) in _FIELDS.items():
        # The post-close group may not have been populated yet in an intraday snapshot.
        if key not in data and not name.startswith("post_close_"):
            raise ValueError("Required SZSE quote field missing")
        raw = data.get(key)
        display, display_unit, decimals = _display(raw, raw_unit, unit)
        fields[name] = {
            "raw_value": raw,
            "raw_unit": raw_unit,
            "display_value": display,
            "display_unit": display_unit,
            "display_decimals": decimals,
        }
    return {
        "symbol": "SZ000001",
        "source": "szse_public_display",
        "source_page": _SOURCE,
        "market_time": market_time.isoformat(),
        "fields": fields,
    }


def read_reference() -> dict:
    """Fetch one public quote. HTTP, schema and parsing failures propagate."""
    max_bytes = 256 * 1024
    with build_opener(_NoRedirect).open(_URL, timeout=8) as response:
        if response.status != 200 or response.headers.get_content_type() != "application/json":
            raise ValueError("Expected a successful SZSE JSON response")
        body = response.read(max_bytes + 1)
    if len(body) > max_bytes:
        raise ValueError("SZSE response too large")
    return _project(json.loads(body))
