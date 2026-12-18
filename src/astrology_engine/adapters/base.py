from typing import Any, Protocol

from astrology_engine.models import BirthData, CalculationResult


class EngineNotInstalledError(RuntimeError):
    """The upstream package behind an adapter is not installed."""


class ChartAdapter(Protocol):
    name: str
    license: str

    def available(self) -> bool:
        """True if the upstream package can be imported."""
        ...

    def calculate_chart(self, birth: BirthData, **settings: Any) -> CalculationResult:
        """Return normalized chart data with complete provenance."""
        ...
