"""Optional local Vedic chart adapter backed by jyotishganit (MIT).

Install: pip install -e ".[vedic]"

The upstream package is imported lazily so the core package remains lightweight.

Offline setup: jyotishganit normally downloads NASA JPL DE421 and the Hipparcos
star catalogue on first run. This adapter instead copies DE421 from the
skyfield-data package, and if the Hipparcos catalogue is not on disk it supplies
Spica (HIP 65474) from fixed catalogue values. Spica anchors the True Chitra
Paksha ayanamsa, so a warning is recorded whenever the built-in values are used.
"""
from __future__ import annotations

import importlib.util
import os
import shutil
from datetime import datetime
from importlib import import_module, metadata
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from astrology_engine.adapters.base import EngineNotInstalledError
from astrology_engine.models import BirthData, CalculationMetadata, CalculationResult

# Hipparcos main catalogue, HIP 65474 (Spica), epoch J1991.25.
_SPICA = {
    "ra_deg": 201.29824728,
    "dec_deg": -11.16131949,
    "pm_ra_mas": -42.50,
    "pm_dec_mas": -31.73,
    "parallax_mas": 12.44,
    "epoch_jd": 2448349.0625,  # J1991.25
}

_patched_spica = False


def _to_plain(value: Any) -> Any:
    """Turn numpy numbers, datetimes and nested containers into JSON-friendly values."""
    if isinstance(value, dict):
        return {str(k): _to_plain(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_to_plain(v) for v in value]
    if isinstance(value, datetime):
        return value.isoformat()
    if hasattr(value, "item") and callable(value.item):
        try:
            return value.item()
        except (TypeError, ValueError):
            pass
    return value


def _prepare_offline_data() -> list[str]:
    """Copy bundled ephemeris files and patch Spica if needed. Returns warnings."""
    global _patched_spica
    warnings: list[str] = []
    try:
        from jyotishganit.core import astronomical as astro
    except ImportError:
        return warnings

    data_dir = astro.DATA_DIR
    if importlib.util.find_spec("skyfield_data"):
        import skyfield_data

        src_root = os.path.dirname(skyfield_data.__file__)
        for root, _dirs, files in os.walk(src_root):
            for fname in ("de421.bsp", "finals2000A.all"):
                target = os.path.join(data_dir, fname)
                if fname in files and not os.path.exists(target):
                    shutil.copy(os.path.join(root, fname), target)

    hip_file = os.path.join(data_dir, "hip_main.dat")
    if not os.path.exists(hip_file) and not _patched_spica:
        from skyfield.api import Star
        from skyfield.units import Angle

        def _builtin_spica() -> Star:
            return Star(
                ra=Angle(degrees=_SPICA["ra_deg"]),
                dec=Angle(degrees=_SPICA["dec_deg"]),
                ra_mas_per_year=_SPICA["pm_ra_mas"],
                dec_mas_per_year=_SPICA["pm_dec_mas"],
                parallax_mas=_SPICA["parallax_mas"],
                epoch=_SPICA["epoch_jd"],
            )

        astro._get_spica = _builtin_spica
        _patched_spica = True
    if _patched_spica:
        warnings.append(
            "Spica position taken from built-in Hipparcos values (HIP 65474), "
            "not the downloaded catalogue."
        )
    return warnings




class JyotishganitAdapter:
    """Calculate Vedic charts through the optional jyotishganit package.

    The upstream library accepts a fixed UTC offset rather than an IANA timezone.
    This adapter derives the offset for the supplied local birth datetime and
    records the timezone and calculation conventions in result metadata.
    """

    name = "jyotishganit"
    license = "MIT"

    def available(self) -> bool:
        return importlib.util.find_spec("jyotishganit") is not None

    def calculate_chart(self, birth: BirthData, **settings: Any) -> CalculationResult:
        try:
            upstream = import_module("jyotishganit")
        except ImportError as exc:
            raise EngineNotInstalledError(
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

        offline_warnings = _prepare_offline_data() if hasattr(upstream, "core") else []
        chart = upstream.calculate_birth_chart(
            birth_date=local_time,
            latitude=birth.latitude,
            longitude=birth.longitude,
            timezone_offset=timezone_offset,
            location_name=birth.place_name or "unknown",
            name=settings.get("name") or "native",
        )
        payload = upstream.get_birth_chart_json(chart)
        if not isinstance(payload, dict):
            raise TypeError("jyotishganit returned an unexpected chart JSON structure")

        try:
            engine_version = metadata.version("jyotishganit")
        except metadata.PackageNotFoundError:
            engine_version = getattr(upstream, "__version__", None)

        warnings = [
            ("Upstream jyotishganit currently documents True Chitra Paksha ayanamsa "
            "and whole-sign houses as its standard conventions."),
            ("The upstream API accepts a numeric UTC offset. This adapter resolves "
            "the offset from the supplied IANA timezone at the birth datetime."),
            ("Verify historical timezone/DST data and chart results against an "
            "independent ephemeris before using reports for professional readings."),
        ]
        warnings.extend(offline_warnings)
        if "timezone_offset" in settings:
            warnings.append(
                "A caller-supplied timezone_offset was ignored; the IANA timezone "
                "in BirthData is authoritative."
            )

        metadata_record = CalculationMetadata(
            engine=self.name,
            engine_version=engine_version,
            zodiac="sidereal",
            ayanamsa=_ayanamsa_label(chart),
            house_system="whole sign (upstream documented default)",
            ephemeris="JPL DE421 via Skyfield (upstream documented default)",
            settings={
                "license": self.license,
                "dasha": "Vimshottari",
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
        # Full upstream JSON is kept as-is; "normalized" adds an engine-neutral summary
        # shared with the other adapters (used by the CLI and cross-engine tests).
        if hasattr(chart, "d1_chart"):
            payload["normalized"] = normalize_chart(chart)
        return CalculationResult(
            calculation_type="vedic_birth_chart",
            data=payload,
            metadata=metadata_record,
        )


def _ayanamsa_label(chart: Any) -> str:
    ayanamsa = getattr(chart, "ayanamsa", None)
    if ayanamsa is None:
        return "True Chitra Paksha (upstream default)"
    return f"{ayanamsa.name} ({float(ayanamsa.value):.6f} deg)"


def normalize_chart(chart: Any) -> dict[str, Any]:
    """Engine-neutral summary of a jyotishganit VedicBirthChart."""
    lagna = chart.d1_chart.houses[0]
    panchanga = chart.panchanga
    mahadashas = chart.dashas.all.get("mahadashas", {})
    return {
        "lagna": {
            "sign": lagna.sign,
            "degree": round(float(lagna.sign_degrees), 4),
            "nakshatra": lagna.nakshatra,
            "pada": lagna.pada,
        },
        "planets": [
            {
                "planet": p.celestial_body,
                "sign": p.sign,
                "degree": round(float(p.sign_degrees), 4),
                "house": p.house,
                "nakshatra": p.nakshatra,
                "pada": p.pada,
                "motion": p.motion_type,
                "dignity": getattr(p.dignities, "dignity", None),
            }
            for p in chart.d1_chart.planets
        ],
        "houses": [
            {"house": h.number, "sign": h.sign, "lord": h.lord, "occupants": _to_plain(h.occupants)}
            for h in chart.d1_chart.houses
        ],
        "panchanga": {
            "tithi": panchanga.tithi,
            "nakshatra": panchanga.nakshatra,
            "yoga": panchanga.yoga,
            "karana": panchanga.karana,
            "vaara": panchanga.vaara,
        },
        "dasha_balance_years": _to_plain(chart.dashas.balance),
        "mahadashas": [
            {"lord": lord, "start": _to_plain(v["start"]), "end": _to_plain(v["end"])}
            for lord, v in mahadashas.items()
        ],
        "divisional_charts_available": sorted(chart.divisional_charts.keys()),
    }
