"""CSV export for ledger summaries."""

import csv
import io


def to_csv(summary):
    """Render a summary dict as CSV text.

    Header: provider,gross_huf. Rows sorted by provider name, two decimals,
    standard CSV quoting, LF line endings.
    """
    if summary is None:
        summary = {}
    rows = sorted(summary.items(), key=lambda item: item[0])
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator="\n", quoting=csv.QUOTE_MINIMAL)
    writer.writerow(["provider", "gross_huf"])
    for provider, amount in rows:
        value = _format_amount(amount)
        writer.writerow([provider, value])
    return buffer.getvalue()


def _format_amount(amount):
    from decimal import Decimal, InvalidOperation

    try:
        decimal_value = Decimal(str(amount))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError("amount must be a number")
    return "{:.2f}".format(decimal_value)
