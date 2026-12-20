"""Deterministic quality checks for quote and OHLCV records."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
import math
from typing import Any, Mapping

@dataclass(frozen=True)
class QualityIssue:
    code: str
    field: str
    message: str

@dataclass
class QualityReport:
    issues: list[QualityIssue] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not self.issues

    def add(self, code: str, field: str, message: str) -> None:
        self.issues.append(QualityIssue(code, field, message))

    def to_dict(self) -> dict:
        return {"ok": self.ok, "issues": [i.__dict__ for i in self.issues], "metrics": self.metrics}

def _number(value: Any) -> float | None:
    if isinstance(value, bool): return None
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None

def parse_timestamp(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        dt = value
    elif isinstance(value, (int, float)) and not isinstance(value, bool):
        try: dt = datetime.fromtimestamp(float(value), tz=timezone.utc)
        except (OverflowError, OSError, ValueError): return None
    elif isinstance(value, str):
        raw = value.strip()
        if not raw: return None
        try:
            dt = datetime.fromtimestamp(float(raw), tz=timezone.utc)
        except (ValueError, OverflowError, OSError):
            try: dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            except ValueError: return None
    else:
        return None
    if dt.tzinfo is None: return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)

def validate_quote(record: Mapping[str, Any], *, now: datetime | None = None, max_age_seconds: float | None = None) -> QualityReport:
    report = QualityReport()
    price = _number(record.get("price"))
    if price is None or price <= 0: report.add("invalid_price", "price", "Price must be a finite number greater than zero.")
    ts = parse_timestamp(record.get("timestamp"))
    if ts is None: report.add("invalid_timestamp", "timestamp", "Timestamp must be a valid epoch or ISO-8601 value.")
    else:
        current = now or datetime.now(timezone.utc)
        if current.tzinfo is None: current = current.replace(tzinfo=timezone.utc)
        age = (current.astimezone(timezone.utc) - ts).total_seconds()
        report.metrics["age_seconds"] = age
        if age < -300: report.add("future_timestamp", "timestamp", "Timestamp is more than 5 minutes in the future.")
        if max_age_seconds is not None and age > max_age_seconds: report.add("stale_quote", "timestamp", "Quote exceeds configured maximum age.")
    bid, ask = _number(record.get("bid")), _number(record.get("ask"))
    if bid is not None and ask is not None and (bid < 0 or ask < 0 or ask < bid):
        report.add("crossed_or_negative_market", "bid/ask", "Bid and ask must be non-negative and ask must not be below bid.")
    report.metrics["price"] = price
    return report

def validate_ohlcv(record: Mapping[str, Any]) -> QualityReport:
    report = QualityReport()
    vals = {k: _number(record.get(k)) for k in ("open", "high", "low", "close", "volume")}
    for k, v in vals.items():
        if v is None: report.add("missing_or_invalid_numeric", k, f"{k} must be a finite number.")
    if all(vals[k] is not None for k in ("open", "high", "low", "close")):
        if vals["low"] <= 0 or vals["high"] < vals["low"]: report.add("invalid_price_range", "high/low", "OHLC price range is invalid.")
        if not (vals["low"] <= vals["open"] <= vals["high"] and vals["low"] <= vals["close"] <= vals["high"]):
            report.add("ohlc_out_of_range", "open/high/low/close", "Open and close must lie within low/high.")
    if vals["volume"] is not None and vals["volume"] < 0: report.add("negative_volume", "volume", "Volume cannot be negative.")
    report.metrics.update(vals)
    return report