"""Optional upstream calculation-engine adapters. Engines are imported only when used."""

from astrology_engine.adapters.base import ChartAdapter, EngineNotInstalledError
from astrology_engine.adapters.jyotishganit import JyotishganitAdapter
from astrology_engine.adapters.swisseph_adapter import SwissEphemerisAdapter

ADAPTERS: dict[str, type] = {
    "jyotishganit": JyotishganitAdapter,
    "swisseph": SwissEphemerisAdapter,
}


def get_adapter(name: str) -> ChartAdapter:
    try:
        return ADAPTERS[name]()
    except KeyError:
        raise ValueError(f"unknown engine '{name}'. Choose from: {', '.join(ADAPTERS)}") from None


__all__ = [
    "ADAPTERS",
    "ChartAdapter",
    "EngineNotInstalledError",
    "JyotishganitAdapter",
    "SwissEphemerisAdapter",
    "get_adapter",
]
