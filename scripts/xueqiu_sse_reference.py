"""Read the SSE public display for SH600519 using the fields selected by its company page.

The page loads the field mapping and formatting from
https://www.sse.com.cn/xhtml/home/2021public/querySearch/search_stocksDepositoryReceipts_2021.js
The regular and post-close figures occupy separate columns on that page.
"""

import json
import re
from datetime import datetime, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal
from urllib.request import HTTPRedirectHandler, build_opener

_SOURCE = (
    "https://www.sse.com.cn/assortment/stock/list/info/company/index.shtml?COMPANY_CODE=600519"
)
_FIELDS = {
    # API field: output key, API unit, page unit, divisor, page decimal places
    "last": ("price", "CNY/share", "元", 1, 2),
    "prev_close": ("previous_close", "CNY/share", "元", 1, 2),
    "change": ("change", "CNY/share", "元", 1, 2),
    "chg_rate": ("percent", "percentage_point", "%", 1, 2),
    "volume": ("volume", "share", "手", 100, 0),
    "amount": ("amount", "CNY", "万元", 10000, 2),
    "fp_volume": ("post_close_volume", "share", "手", 100, 0),
    "fp_amount": ("post_close_amount", "CNY", "万元", 10000, 2),
}
_SELECT = (*_FIELDS, "tradephase")
_URL = "https://yunhq.sse.com.cn:32042/v1/sh1/snap/600519?select=" + ",".join(_SELECT)


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _project(payload):
    if not isinstance(payload, dict) or payload.get("code") != "600519":
        raise ValueError("SSE returned a different security")
    data = payload.get("snap")
    if not isinstance(data, list) or len(data) != len(_SELECT):
        raise ValueError("SSE snapshot layout changed")
    raw = dict(zip(_SELECT, data))
    date = str(payload.get("date"))
    clock = str(payload.get("time"))
    if not re.fullmatch(r"[0-9]{8}", date) or not re.fullmatch(r"[0-9]{5,6}", clock):
        raise ValueError("Invalid SSE display timestamp")
    stamp = datetime.strptime(date + clock.zfill(6), "%Y%m%d%H%M%S")
    if not isinstance(raw["tradephase"], str) or not raw["tradephase"].strip():
        raise ValueError("Missing SSE display phase")
    suspended = "".join(raw["tradephase"].split()) == "P1"
    fields = {}
    for field, (key, raw_unit, unit, divisor, decimals) in _FIELDS.items():
        value = raw[field]
        # Compare before float conversion. Non-finite values and magnitudes outside
        # the page's fixed-point Number range cannot represent a usable stock quote.
        if value is not None and (
            type(value) not in (int, float) or not -(10**21) < value < 10**21
            or (field in {"volume", "amount", "fp_volume", "fp_amount"} and value < 0)
        ):
            raise ValueError("Invalid SSE numeric field")
        display = None
        if value is not None and not suspended and (raw["last"] or field == "prev_close"):
            # The JS page divides as a Number then uses toFixed. Preserve its rounding.
            number = Decimal.from_float(value / divisor)
            display = str(number.quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP))
            if field.startswith("fp_") and value == 0:
                display = "0"
                decimals = 0
        fields[key] = {
            "raw_value": value,
            "raw_unit": raw_unit,
            "display_value": display,
            "display_unit": unit,
            "display_decimals": decimals,
        }
    return {
        "symbol": "SH600519",
        "source": "sse_public_display",
        "source_page": _SOURCE,
        "market_time": stamp.replace(tzinfo=timezone(timedelta(hours=8))).isoformat(),
        "fields": fields,
    }


def read_reference() -> dict:
    """Retrieve one anonymous public snapshot. Network and validation errors propagate."""
    with build_opener(_NoRedirect).open(_URL, timeout=8) as response:
        if response.status != 200 or response.headers.get_content_type() != "application/json":
            raise ValueError("Expected a successful SSE JSON response")
        body = response.read(8193)
    if len(body) > 8192:
        raise ValueError("SSE response too large")
    return _project(json.loads(body))
