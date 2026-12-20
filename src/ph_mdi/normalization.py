"""Small canonical quote model; provider-specific adapters remain outside this package."""
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Mapping
from .quality import parse_timestamp

@dataclass(frozen=True)
class NormalizedQuote:
    symbol: str
    price: float
    timestamp: datetime
    provider: str
    currency: str | None = None
    bid: float | None = None
    ask: float | None = None

    def to_dict(self) -> dict:
        return {
            "symbol": self.symbol, "price": self.price,
            "timestamp": self.timestamp.isoformat().replace("+00:00", "Z"),
            "provider": self.provider, "currency": self.currency,
            "bid": self.bid, "ask": self.ask,
        }

def normalize_quote(record: Mapping[str, Any], *, provider: str) -> NormalizedQuote:
    symbol = str(record.get("symbol") or "").strip().upper()
    if not symbol: raise ValueError("symbol is required")
    try: price = float(record["price"])
    except (KeyError, TypeError, ValueError): raise ValueError("price must be numeric") from None
    if price <= 0: raise ValueError("price must be greater than zero")
    ts = parse_timestamp(record.get("timestamp"))
    if ts is None: raise ValueError("timestamp is invalid")
    def optional_num(k):
        v=record.get(k)
        if v is None: return None
        try: return float(v)
        except (TypeError,ValueError): raise ValueError(f"{k} must be numeric") from None
    return NormalizedQuote(symbol, price, ts.astimezone(timezone.utc), provider.strip(), record.get("currency"), optional_num("bid"), optional_num("ask"))