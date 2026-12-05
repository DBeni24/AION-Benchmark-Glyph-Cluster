# Changes (block-01)

Fixed `scheduler.pick(jobs, available, remaining)`:

- Return `None` when `available` is falsy.
- Only `queued` jobs with non-negative integer `cost` that fits (`cost <= remaining`) are eligible.
- Higher priority wins; ties resolve by input order.
- Input is not mutated.
- Added tests in `tests/test_scheduler.py`.
