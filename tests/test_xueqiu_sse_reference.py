"""Synthetic snapshots for the SSE public display projection."""

import pytest

from scripts.xueqiu_sse_reference import _project


@pytest.fixture
def snapshot():
    return {
        "code": "600519",
        "date": 20261127,
        "time": 94507,
        "snap": [10.25, 10.00, 0.25, 2.50, 12350, 123456.78, 200, 2050.0, "T11 "],
    }


def test_projects_timestamp_and_preserves_raw_and_display_units(snapshot):
    result = _project(snapshot)
    assert result["symbol"] == "SH600519"
    assert result["market_time"] == "2026-11-27T09:45:07+08:00"
    fields = result["fields"]
    assert fields["volume"] == {
        "raw_value": 12350,
        "raw_unit": "share",
        "display_value": "124",
        "display_unit": "手",
        "display_decimals": 0,
    }
    assert fields["amount"] == {
        "raw_value": 123456.78,
        "raw_unit": "CNY",
        "display_value": "12.35",
        "display_unit": "万元",
        "display_decimals": 2,
    }
    assert fields["post_close_volume"]["display_value"] == "2"
    assert fields["post_close_amount"]["raw_value"] == 2050.0
    assert fields["post_close_amount"]["display_value"] == "0.20"
    assert fields["previous_close"]["display_value"] == "10.00"


def test_preserves_unknown_separately_from_zero(snapshot):
    snapshot["snap"][6:8] = [None, 0]
    fields = _project(snapshot)["fields"]
    assert fields["post_close_volume"]["raw_value"] is None
    assert fields["post_close_volume"]["display_value"] is None
    assert fields["post_close_amount"]["raw_value"] == 0
    assert fields["post_close_amount"]["display_value"] == "0"
    assert fields["post_close_amount"]["display_decimals"] == 0


def test_padded_suspension_code_keeps_raw_values_without_claiming_visible_quotes(snapshot):
    snapshot["snap"][-1] = "P 1 "
    fields = _project(snapshot)["fields"]
    assert fields["volume"]["raw_value"] == 12350
    assert all(field["display_value"] is None for field in fields.values())


@pytest.mark.parametrize("quantity_index", [4, 5, 6, 7])
def test_rejects_negative_quantities(snapshot, quantity_index):
    snapshot["snap"][quantity_index] = -1
    with pytest.raises(ValueError, match="numeric field"):
        _project(snapshot)


def test_rejects_a_snapshot_for_another_security(snapshot):
    with pytest.raises(ValueError, match="different security"):
        _project({**snapshot, "code": "601519"})


@pytest.mark.parametrize(
    "invalid",
    [True, "10.25", float("nan"), float("inf"), 10**1000, 1e280],
    ids=["boolean", "string", "nan", "infinity", "oversized-int", "oversized-float"],
)
def test_rejects_invalid_fields_with_value_error(snapshot, invalid):
    snapshot["snap"][0] = invalid
    with pytest.raises(ValueError, match="numeric field"):
        _project(snapshot)
