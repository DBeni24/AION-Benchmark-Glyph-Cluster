# Changes (block-04)

- `ledger/report.py`: implemented `summarize(rows, month, vat=0.27)` returning
  provider -> gross HUF. Filters by month and status (success/failed), keeps
  first occurrence per id, validates input (ValueError on bad data), rounds
  per-provider gross to 2 decimals with Decimal ROUND_HALF_UP.
- `ledger/export.py`: implemented `to_csv(summary)` with header
  `provider,gross_huf`, provider-sorted rows, 2 decimals, standard CSV
  quoting, LF line endings.
- Added tests in `tests/test_ledger.py`.
- Public API (`ledger/__init__.py`) unchanged.
