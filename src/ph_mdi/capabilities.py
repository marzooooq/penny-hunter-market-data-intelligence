"""Explicit provider capability declarations; unknown never implies support."""
from dataclasses import dataclass, field
from enum import Enum

class CapabilityLevel(str, Enum):
    SUPPORTED = "supported"
    UNSUPPORTED = "unsupported"
    UNKNOWN = "unknown"
    SYNTHETIC_ONLY = "synthetic_only"

class Capability(str, Enum):
    QUOTES = "quotes"
    OHLCV = "ohlcv"
    LEVEL1 = "level1"
    MARKET_BY_PRICE_L2 = "market_by_price_l2"
    MARKET_BY_ORDER_MBO = "market_by_order_mbo"
    EXCHANGE_NATIVE_ITCH = "exchange_native_itch"
    HISTORICAL = "historical"
    STREAMING = "streaming"

@dataclass(frozen=True)
class ProviderCapabilities:
    provider: str
    values: dict[Capability, CapabilityLevel] = field(default_factory=dict)
    evidence: dict[str, str] = field(default_factory=dict)

    def level(self, capability: Capability) -> CapabilityLevel:
        return self.values.get(capability, CapabilityLevel.UNKNOWN)

    def supports(self, capability: Capability) -> bool:
        return self.level(capability) == CapabilityLevel.SUPPORTED

    def to_dict(self) -> dict:
        return {
            "provider": self.provider,
            "capabilities": {k.value: self.level(k).value for k in Capability},
            "evidence": dict(self.evidence),
        }