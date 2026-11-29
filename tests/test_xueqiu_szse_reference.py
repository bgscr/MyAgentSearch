"""Offline checks of the public SZSE single-stock display mapping."""

import pytest

from scripts.xueqiu_szse_reference import _project


@pytest.fixture
def snapshot():
    return {
        "code": "0",
        "datetime": "2026-11-27 15:31",
        "data": {
            "code": "000001", "name": "平安银行", "groupId": 1,
            "marketTime": "2026-11-27 15:30:08",
            "now": "12.23", "close": "12.45", "delta": "-0.22", "deltaPercent": "-1.77",
            "volume": 2122408, "amount": 2605535116.6,
            "volumeAhT": 585, "amountAhT": 715455,
            "unrelated": "must not enter evidence",
        },
    }


def test_maps_display_fields_and_exchange_timestamp(snapshot):
    row = _project(snapshot)
    assert row["source"] == "szse_public_display"
    assert row["symbol"] == "SZ000001"
    assert row["source_page"] == "https://www.szse.cn/market/trend/index.html?code=000001"
    assert row["market_time"] == "2026-11-27T15:30:08+08:00"
    fields = row["fields"]
    assert set(fields) == {
        "price", "previous_close", "change", "percent",
        "volume", "amount", "post_close_volume", "post_close_amount",
    }
    assert fields["volume"] == {
        "raw_value": 2122408, "raw_unit": "lot",
        "display_value": "212.24", "display_unit": "万手", "display_decimals": 2,
    }
    assert fields["amount"] == {
        "raw_value": 2605535116.6, "raw_unit": "CNY",
        "display_value": "26.06", "display_unit": "亿元", "display_decimals": 2,
    }
    assert fields["post_close_volume"]["display_value"] == "585"
    assert fields["post_close_volume"]["display_decimals"] == 0
    assert fields["post_close_volume"]["display_unit"] == "手"
    assert fields["post_close_amount"]["display_value"] == "71.55"
    assert fields["post_close_amount"]["display_unit"] == "万元"
    assert fields["previous_close"]["display_value"] == "12.45"
    assert fields["change"]["display_value"] == "-0.22"
    assert fields["percent"]["display_unit"] == "%"


def test_zeros_do_not_replace_missing_values(snapshot):
    snapshot["data"].update(volume=0, amount=0, volumeAhT=None)
    del snapshot["data"]["amountAhT"]
    fields = _project(snapshot)["fields"]
    assert fields["volume"]["display_value"] == "0"
    assert fields["amount"]["display_value"] == "0.00"
    assert fields["post_close_volume"]["raw_value"] is None
    assert fields["post_close_amount"]["display_value"] is None


@pytest.mark.parametrize("field,value", [
    ("name", "其他"), ("code", "000002"), ("groupId", 17), ("groupId", True),
    ("marketTime", "2026-11-32 15:30:00"), ("marketTime", None),
    ("volume", False), ("amount", float("nan")), ("now", "unknown"),
    ("volumeAhT", -2), ("amount", 10**1000),
])
def test_invalid_snapshots_are_rejected(snapshot, field, value):
    snapshot["data"][field] = value
    with pytest.raises(ValueError):
        _project(snapshot)


def test_missing_compulsory_field_and_error_response_are_rejected(snapshot):
    del snapshot["data"]["amount"]
    with pytest.raises(ValueError, match="missing"):
        _project(snapshot)
    with pytest.raises(ValueError, match="succeed"):
        _project({"code": "-1", "data": snapshot["data"]})
