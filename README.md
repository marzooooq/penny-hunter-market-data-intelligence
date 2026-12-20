# Penny Hunter Market Data Intelligence

A small, provider-neutral Python library for validating and normalizing market-data records and describing provider capabilities explicitly.

> **Status: experimental pre-release.** This is a clean-room starter implementation of general-purpose primitives. It is not the Penny Hunter application and does not contain its scanners, ranking logic, strategies, database, provider credentials, user data, or production configuration. No provider integration is included.

## Features

- Quote validation: finite positive price, timestamp parsing, staleness, future-time checks, and basic bid/ask sanity.
- OHLCV validation: numeric integrity, price-range consistency, and non-negative volume.
- Canonical quote normalization into UTC timestamps.
- Explicit capability levels: `supported`, `unsupported`, `unknown`, and `synthetic_only`.
- MBO and MBP/L2 remain distinct capabilities; synthetic fixture support is never represented as live provider support.

## Install

```bash
python -m pip install -e '.[test]'
pytest
```

## Quick example

```python
from ph_mdi import validate_quote, normalize_quote

raw = {"symbol": "AAPL", "price": 190.25, "timestamp": "2026-01-01T14:30:00Z"}
report = validate_quote(raw, max_age_seconds=120)
if report.ok:
    quote = normalize_quote(raw, provider="example-feed")
    print(quote.to_dict())
```

## Data and provider limitations

This package does not fetch, store, or redistribute market data. Users are responsible for complying with the terms of their chosen data provider and exchange. Capability declarations must be backed by documented provider evidence. A generic order book, aggregated depth, or OHLCV bars must not be described as market-by-order (MBO).

## License

Released under the MIT License. See [LICENSE](LICENSE).