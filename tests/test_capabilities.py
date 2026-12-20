from ph_mdi.capabilities import Capability, CapabilityLevel, ProviderCapabilities

def test_unknown_is_not_assumed_supported():
    caps=ProviderCapabilities("example")
    assert caps.level(Capability.MARKET_BY_ORDER_MBO) is CapabilityLevel.UNKNOWN
    assert not caps.supports(Capability.MARKET_BY_ORDER_MBO)

def test_synthetic_is_distinct_from_supported():
    caps=ProviderCapabilities("fixture",{Capability.MARKET_BY_ORDER_MBO:CapabilityLevel.SYNTHETIC_ONLY})
    assert not caps.supports(Capability.MARKET_BY_ORDER_MBO)