import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from decimal import Decimal

from ledger.report import summarize
from ledger.export import to_csv


def _row(**kw):
    base = {
        "id": "1",
        "timestamp": "2024-03-15",
        "provider": "openai",
        "net_huf": "100.00",
        "status": "success",
    }
    base.update(kw)
    return base


def test_empty_list():
    assert summarize([], "2024-03") == {}


def test_basic_success_and_failed():
    rows = [
        _row(id="1", net_huf="100.00"),
        _row(id="2", net_huf="200.00", status="failed"),
    ]
    res = summarize(rows, "2024-03", vat=0.27)
    # (100+200)*1.27 = 381.00
    assert res == {"openai": Decimal("381.00")}


def test_cancelled_excluded():
    rows = [
        _row(id="1", net_huf="100.00", status="cancelled"),
    ]
    assert summarize(rows, "2024-03") == {}


def test_month_filter():
    rows = [
        _row(id="1", timestamp="2024-02-15", net_huf="100.00"),
        _row(id="2", timestamp="2024-03-15", net_huf="100.00"),
    ]
    res = summarize(rows, "2024-03")
    assert res == {"openai": Decimal("127.00")}


def test_duplicate_id_first_occurrence():
    rows = [
        _row(id="1", net_huf="100.00"),
        _row(id="1", net_huf="999.00"),
    ]
    res = summarize(rows, "2024-03")
    assert res == {"openai": Decimal("127.00")}


def test_multiple_providers():
    rows = [
        _row(id="1", provider="a", net_huf="100.00"),
        _row(id="2", provider="b", net_huf="100.00"),
    ]
    res = summarize(rows, "2024-03", vat=0)
    assert res == {"a": Decimal("100.00"), "b": Decimal("100.00")}


def test_rounding_half_up():
    # 0.005 * 1.0 with half-up -> 0.01? net 0.005? Use amounts producing .005
    rows = [_row(id="1", net_huf="0.005", status="success")]
    # net sum 0.005, vat 0 -> gross 0.005 -> round half up to 0.01
    res = summarize(rows, "2024-03", vat=0)
    assert res == {"openai": Decimal("0.01")}


def test_vat_non_negative():
    try:
        summarize([], "2024-03", vat=-0.1)
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def test_negative_net_raises():
    try:
        summarize([_row(net_huf="-5")], "2024-03")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def test_invalid_date_raises():
    try:
        summarize([_row(timestamp="2024-13-40")], "2024-03")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def test_missing_key_raises():
    bad = {"id": "1", "timestamp": "2024-03-15", "provider": "x", "net_huf": "1"}
    # missing status
    try:
        summarize([bad], "2024-03")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def test_non_decimal_net_raises():
    try:
        summarize([_row(net_huf="abc")], "2024-03")
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError")


def test_to_csv_basic():
    summary = {"b": Decimal("2.50"), "a": Decimal("1.00")}
    out = to_csv(summary)
    assert out == "provider,gross_huf\na,1.00\nb,2.50\n"


def test_to_csv_quoting():
    summary = {"has,comma": Decimal("3.00")}
    out = to_csv(summary)
    assert '"has,comma",3.00' in out
    assert out.endswith("\n")


def test_to_csv_lf():
    out = to_csv({})
    assert "\r" not in out
    assert out == "provider,gross_huf\n"
