from datetime import datetime, timezone, timedelta
from ph_mdi.quality import validate_quote, validate_ohlcv

def test_valid_quote():
    now=datetime(2026,1,1,tzinfo=timezone.utc)
    r=validate_quote({"price":10,"timestamp":now.isoformat()},now=now,max_age_seconds=10)
    assert r.ok

def test_stale_quote_detected():
    now=datetime(2026,1,1,tzinfo=timezone.utc)
    r=validate_quote({"price":10,"timestamp":(now-timedelta(seconds=20)).isoformat()},now=now,max_age_seconds=10)
    assert "stale_quote" in [x.code for x in r.issues]

def test_invalid_price_and_future_timestamp():
    now=datetime(2026,1,1,tzinfo=timezone.utc)
    r=validate_quote({"price":float('nan'),"timestamp":(now+timedelta(hours=1)).isoformat()},now=now)
    codes={x.code for x in r.issues}
    assert {"invalid_price","future_timestamp"} <= codes

def test_ohlcv_valid():
    assert validate_ohlcv({"open":10,"high":12,"low":9,"close":11,"volume":100}).ok

def test_ohlcv_invalid_range_and_volume():
    r=validate_ohlcv({"open":13,"high":12,"low":9,"close":11,"volume":-1})
    codes={x.code for x in r.issues}
    assert {"ohlc_out_of_range","negative_volume"} <= codes