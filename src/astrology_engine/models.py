"""Engine-neutral input and result models."""
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class BirthData:
    local_datetime: str
    timezone: str
    latitude: float
    longitude: float
    place_name: str | None = None
    source_note: str | None = None

    def __post_init__(self) -> None:
        if not -90 <= self.latitude <= 90:
            raise ValueError("latitude must be between -90 and 90")
        if not -180 <= self.longitude <= 180:
            raise ValueError("longitude must be between -180 and 180")
        if not self.timezone.strip():
            raise ValueError("timezone is required; do not assume UTC")


@dataclass
class CalculationMetadata:
    engine: str
    engine_version: str | None = None
    zodiac: str | None = None
    ayanamsa: str | None = None
    house_system: str | None = None
    ephemeris: str | None = None
    settings: dict[str, Any] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)


@dataclass
class CalculationResult:
    calculation_type: str
    data: dict[str, Any]
    metadata: CalculationMetadata
