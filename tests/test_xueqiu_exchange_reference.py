"""Check the release-gate archive without contacting either exchange."""

import json

import pytest

from scripts.xueqiu_exchange_reference import sample


def test_records_an_independent_failure_without_losing_the_other_exchange(tmp_path):
    def failing():
        raise OSError("PRIVATE_DETAILS")

    def observed():
        return {
            "symbol": "SH600519",
            "source": "sse_public_display",
            "source_page": "https://www.sse.com.cn/",
            "market_time": "2026-11-30T10:00:01+08:00",
            "fields": {"volume": {"display_value": "25", "display_unit": "手"}},
            "ignored": "UNPROJECTED_DATA",
        }

    readers = [
        ("SH600519", "sse_public_display", observed),
        ("SZ000001", "szse_public_display", failing),
    ]
    summary, code = sample(tmp_path, "202611301000", readers=readers)
    assert code == 3
    content = (tmp_path / summary["filename"]).read_text()
    assert "PRIVATE_DETAILS" not in content and "UNPROJECTED_DATA" not in content
    result = json.loads(content)
    assert result["sample_id"] == "202611301000"
    assert [r["status"] for r in result["rows"]] == ["observed", "unavailable"]
    assert "market_time" not in result["rows"][1]
    assert result["rows"][0]["fields"]["volume"]["display_value"] == "25"
    for sid in ("202611301000", "../x"):
        assert sample(tmp_path, sid, readers=[("x", "y", lambda: pytest.fail("retried"))])[1] == 2
    assert (tmp_path / summary["filename"]).read_text() == content
