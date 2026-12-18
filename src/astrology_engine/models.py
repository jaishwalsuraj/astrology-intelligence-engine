"""Engine-neutral input and result models."""
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime, timedelta
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


@dataclass(frozen=True)
class BirthData:
    """Birth moment and place.

    local_datetime: ISO local clock time, e.g. "2000-01-01T12:00".
    timezone: IANA name (preferred, e.g. "Asia/Kolkata", which also handles
    historical offsets such as India's +06:30 war time in 1942-45) or a fixed
    offset such as "+05:30".
    """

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

    def parsed_local_datetime(self) -> datetime:
        dt = datetime.fromisoformat(self.local_datetime)
        if dt.tzinfo is not None:
            raise ValueError("local_datetime must be local clock time without an offset")
        return dt

    def utc_offset_hours(self) -> float:
        """UTC offset in hours at the birth moment."""
        tz = self.timezone.strip()
        if tz[0] in "+-":
            sign = -1 if tz[0] == "-" else 1
            hours, _, minutes = tz[1:].partition(":")
            return sign * (int(hours) + int(minutes or 0) / 60)
        try:
            zone = ZoneInfo(tz)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError(f"unknown timezone '{tz}'; use an IANA name or +HH:MM") from None
        offset = self.parsed_local_datetime().replace(tzinfo=zone).utcoffset() or timedelta(0)
        return offset.total_seconds() / 3600

    def utc_datetime(self) -> datetime:
        local = self.parsed_local_datetime()
        return (local - timedelta(hours=self.utc_offset_hours())).replace(tzinfo=UTC)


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

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
