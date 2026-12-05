"""Monthly gross cost summary for the ledger package."""

from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

_VALID_STATUSES = {"success", "failed"}


def _to_decimal(value):
    if isinstance(value, bool):
        raise ValueError("net_huf must be a number")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("net_huf must be a decimal number")
    if not result.is_finite():
        raise ValueError("net_huf must be finite")
    if result < 0:
        raise ValueError("net_huf must not be negative")
    return result


def _parse_date(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be an ISO date string")
    # Strict YYYY-MM-DD validation.
    if len(value) != 10 or value[4] != "-" or value[7] != "-":
        raise ValueError("timestamp must be YYYY-MM-DD")
    year_str, month_str, day_str = value[:4], value[5:7], value[8:10]
    if not (year_str.isdigit() and month_str.isdigit() and day_str.isdigit()):
        raise ValueError("timestamp must be YYYY-MM-DD")
    try:
        parsed = date(int(year_str), int(month_str), int(day_str))
    except ValueError:
        raise ValueError("invalid timestamp date")
    return parsed


def _validate_month(month):
    if not isinstance(month, str) or len(month) != 7 or month[4] != "-":
        raise ValueError("month must be YYYY-MM")
    year_str, month_str = month[:4], month[5:7]
    if not (year_str.isdigit() and month_str.isdigit()):
        raise ValueError("month must be YYYY-MM")
    try:
        date(int(year_str), int(month_str), 1)
    except ValueError:
        raise ValueError("invalid month")
    return month


def summarize(rows, month, vat=0.27):
    """Return a dict mapping provider -> gross HUF for the given month.

    Only rows whose timestamp falls in ``month`` and whose status is
    ``success`` or ``failed`` are counted. Duplicate ``id`` values keep the
    first occurrence. ``net_huf`` is converted to Decimal and must be
    non-negative. The final per-provider amount is rounded to 2 decimals
    using ROUND_HALF_UP after applying VAT.
    """
    if rows is None:
        raise ValueError("rows must be a list")
    if not isinstance(rows, (list, tuple)):
        raise ValueError("rows must be a list")
    month = _validate_month(month)

    # Validate vat.
    try:
        vat_decimal = Decimal(str(vat))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("vat must be a number")
    if not vat_decimal.is_finite():
        raise ValueError("vat must be finite")
    if vat_decimal < 0:
        raise ValueError("vat must not be negative")

    multiplier = Decimal(1) + vat_decimal

    required_keys = ("id", "timestamp", "provider", "net_huf", "status")

    # First validate all rows (data integrity).
    validated = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("row must be a dict")
        for key in required_keys:
            if key not in row:
                raise ValueError("missing key: {}".format(key))
        parsed_date = _parse_date(row["timestamp"])
        net = _to_decimal(row["net_huf"])
        validated.append((row, parsed_date, net))

    # Dedup by id: first occurrence counts. Then apply month/status filters.
    seen_ids = set()
    aggregates = {}  # provider -> Decimal net sum
    for row, parsed_date, net in validated:
        row_id = row["id"]
        if row_id in seen_ids:
            continue
        seen_ids.add(row_id)

        if parsed_date.strftime("%Y-%m") != month:
            continue
        status = row["status"]
        if status not in _VALID_STATUSES:
            continue

        provider = row["provider"]
        aggregates.setdefault(provider, Decimal(0))
        aggregates[provider] += net

    # Apply VAT and round per provider.
    result = {}
    for provider in aggregates:
        gross = (aggregates[provider] * multiplier).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        result[provider] = gross
    return result
