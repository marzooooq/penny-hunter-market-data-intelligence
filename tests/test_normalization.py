from ph_mdi.normalization import normalize_quote

def test_normalize_quote():
    q=normalize_quote({"symbol":" aapl ","price":123.4,"timestamp":1767225600},provider="demo")
    assert q.symbol == "AAPL"
    assert q.provider == "demo"
    assert q.to_dict()["timestamp"].endswith("Z")

def test_reject_missing_symbol():
    try: normalize_quote({"price":1,"timestamp":1767225600},provider="demo")
    except ValueError as e: assert "symbol" in str(e)
    else: raise AssertionError("expected ValueError")