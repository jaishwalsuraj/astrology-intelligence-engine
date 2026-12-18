from typing import Any, Protocol
from astrology_engine.models import BirthData, CalculationResult


class ChartAdapter(Protocol):
    name: str

    def calculate_chart(self, birth: BirthData, **settings: Any) -> CalculationResult:
        """Return normalized chart data with complete provenance."""
        ...
