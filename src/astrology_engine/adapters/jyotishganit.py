"""Optional local Vedic chart adapter backed by jyotishganit.

The upstream package is imported lazily so the core package remains lightweight.
"""
from __future__ import annotations

from datetime import datetime
from importlib import import_module, metadata
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from typing import Any

from astrology_engine.adapters.base import ChartAdapter
from astrology_engine.models import BirthData, CalculationMetadata, CalculationResult


class JyotishganitAdapter:
    """Calculate Vedic charts through the optional jyotishganit package.

    The upstream library accepts a fixed UTC offset rather than an IANA timezone.
    This adapter derives the offset for the supplied local birth datetime and
    records the timezone and calculation conventions in result metadata.
    """

    name = "jyotishganit"

    def calculate_chart(self, birth: BirthData, **settings: Any) -> CalculationResult:
        try:
            upstream = import_module("jyotishganit")
        except ImportError as exc:
            raise RuntimeError(
                "The Vedic adapter requires the optional dependency. "
                "Install it with: pip install 'astrology-intelligence-engine[vedic]'"
            ) from exc

        try:
            local_time = datetime.fromisoformat(birth.local_datetime)
        except ValueError as exc:
            raise ValueError(
                "local_datetime must be an ISO 8601 local datetime, "
                "for example '1990-12-09T09:20:00'"
            ) from exc

        if local_time.tzinfo is not None:
            raise ValueError(
                "Pass local_datetime without a UTC offset and provide the IANA "
                "timezone separately, for example timezone='Asia/Kolkata'."
            )

        try:
            timezone = ZoneInfo(birth.timezone)
        except ZoneInfoNotFoundError as exc:
            raise ValueError(f"Unknown IANA timezone: {birth.timezone}") from exc

        aware_local_time = local_time.replace(tzinfo=timezone)
        offset = aware_local_time.utcoffset()
        if offset is None:
            raise ValueError(f"Could not resolve UTC offset for timezone {birth.timezone}")
        timezone_offset = offset.total_seconds() / 3600

        chart = upstream.calculate_birth_chart(
            birth_date=local_time,
            latitude=birth.latitude,
            longitude=birth.longitude,
            timezone_offset=timezone_offset,
            location_name=birth.place_name,
            name=settings.get("name"),
        )
        payload = upstream.get_birth_chart_json(chart)
        if not isinstance(payload, dict):
            raise TypeError("jyotishganit returned an unexpected chart JSON structure")

        try:
            engine_version = metadata.version("jyotishganit")
        except metadata.PackageNotFoundError:
            engine_version = getattr(upstream, "__version__", None)

        warnings = [
            "Upstream jyotishganit currently documents True Chitra Paksha ayanamsa "
            "and whole-sign houses as its standard conventions.",
            "The upstream API accepts a numeric UTC offset. This adapter resolves "
            "the offset from the supplied IANA timezone at the birth datetime.",
            "Verify historical timezone/DST data and chart results against an "
            "independent ephemeris before using reports for professional readings.",
        ]
        if "timezone_offset" in settings:
            warnings.append(
                "A caller-supplied timezone_offset was ignored; the IANA timezone "
                "in BirthData is authoritative."
            )

        metadata_record = CalculationMetadata(
            engine=self.name,
            engine_version=engine_version,
            zodiac="sidereal",
            ayanamsa="True Chitra Paksha (upstream default)",
            house_system="whole sign (upstream documented default)",
            ephemeris="JPL DE421 via Skyfield (upstream documented default)",
            settings={
                "timezone": birth.timezone,
                "timezone_offset_hours": timezone_offset,
                "latitude": birth.latitude,
                "longitude": birth.longitude,
                "location_name": birth.place_name,
                "upstream_settings": {
                    key: value for key, value in settings.items() if key != "name"
                },
            },
            warnings=warnings,
        )
        return CalculationResult(
            calculation_type="vedic_birth_chart",
            data=payload,
            metadata=metadata_record,
        )
