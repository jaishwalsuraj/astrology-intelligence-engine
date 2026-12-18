"""Sidereal positions via Swiss Ephemeris (pyswisseph, AGPL-3.0).

Optional. Install: pip install -e ".[agpl]"
AGPL: fine for personal and research use. If this adapter is used inside a paid
product or hosted service, its source must be published, or a Swiss Ephemeris
professional license must be bought from Astrodienst. Keep it out of client
products unless that is settled.

Used here as an independent cross-check of the jyotishganit chart (Lahiri ayanamsa).
"""

from __future__ import annotations

import importlib.util
from typing import Any

from astrology_engine.adapters.base import EngineNotInstalledError
from astrology_engine.models import BirthData, CalculationMetadata, CalculationResult

SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]
NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu",
    "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni", "Hasta",
    "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha",
    "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
    "Uttara Bhadrapada", "Revati",
]
NAK_SPAN = 360 / 27


def describe_longitude(lon: float) -> dict:
    lon %= 360
    nak_index = int(lon // NAK_SPAN)
    return {
        "longitude": round(lon, 4),
        "sign": SIGNS[int(lon // 30)],
        "degree": round(lon % 30, 4),
        "nakshatra": NAKSHATRAS[nak_index],
        "pada": int((lon % NAK_SPAN) // (NAK_SPAN / 4)) + 1,
    }


class SwissEphemerisAdapter:
    name = "pyswisseph"
    license = "AGPL-3.0"
    install_hint = 'Run: pip install -e ".[agpl]"'

    def available(self) -> bool:
        return importlib.util.find_spec("swisseph") is not None

    def _require(self, birth: BirthData) -> None:
        if not self.available():
            raise EngineNotInstalledError(f"{self.name} is not installed. {self.install_hint}")

    def calculate_chart(self, birth: BirthData, **settings: Any) -> CalculationResult:
        self._require(birth)
        import swisseph as swe

        utc = birth.utc_datetime()
        jd = swe.julday(
            utc.year, utc.month, utc.day, utc.hour + utc.minute / 60 + utc.second / 3600
        )
        swe.set_sid_mode(swe.SIDM_LAHIRI)
        flags = swe.FLG_SIDEREAL | swe.FLG_SWIEPH
        warnings: list[str] = []

        bodies = {
            "Sun": swe.SUN, "Moon": swe.MOON, "Mars": swe.MARS, "Mercury": swe.MERCURY,
            "Jupiter": swe.JUPITER, "Venus": swe.VENUS, "Saturn": swe.SATURN,
            "Rahu": swe.MEAN_NODE,
        }
        planets = []
        for name, body in bodies.items():
            result = swe.calc_ut(jd, body, flags)
            xx = result[0]
            if len(result) > 2 and result[2]:
                warnings.append(str(result[2]).strip())
            row = describe_longitude(xx[0])
            row.update(planet=name, retrograde=xx[3] < 0)
            planets.append(row)
        rahu = next(p for p in planets if p["planet"] == "Rahu")
        ketu = describe_longitude(rahu["longitude"] + 180)
        ketu.update(planet="Ketu", retrograde=True)
        planets.append(ketu)

        _cusps, ascmc = swe.houses_ex(jd, birth.latitude, birth.longitude, b"W", flags)
        return CalculationResult(
            calculation_type="vedic_birth_chart",
            data={"normalized": {"lagna": describe_longitude(ascmc[0]), "planets": planets}},
            metadata=CalculationMetadata(
                engine=self.name,
                engine_version=swe.version,
                zodiac="sidereal",
                ayanamsa=f"Lahiri ({swe.get_ayanamsa_ut(jd):.6f} deg)",
                house_system="whole sign",
                ephemeris="Swiss Ephemeris (Moshier fallback if .se1 files are absent)",
                settings={
                    "license": self.license,
                    "node_type": "mean node",
                    "mode": "geocentric",
                    "timezone": birth.timezone,
                    "utc_offset_hours_used": birth.utc_offset_hours(),
                },
                warnings=sorted(set(warnings)),
            ),
        )
