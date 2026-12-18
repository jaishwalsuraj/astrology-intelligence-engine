# Astrology Intelligence Engine

A modular research and calculation platform for Vedic astrology, Western astrology, ephemeris data, and numerology.

This repository is the application layer. Calculation engines are kept behind adapters so each upstream project can be evaluated, upgraded, replaced, and license-audited independently.

## Initial foundation
- Python package scaffold and metadata
- Engine-neutral birth data and calculation-result models
- Dependency-free Pythagorean and Chaldean name-number utilities
- Adapter interface and upstream integration register
- No upstream source copied and no third-party runtime dependency installed by default

## Quick start
Requires Python 3.11 or newer.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -e ".[dev]"
    pytest

Example:

    from astrology_engine.numerology import pythagorean_name_number, chaldean_name_number
    print(pythagorean_name_number("Suraaj Jaiswal"))
    print(chaldean_name_number("Suraaj Jaiswal"))

## Structure
- src/astrology_engine/models.py: normalized birth and result models
- src/astrology_engine/numerology.py: standalone name calculations
- src/astrology_engine/adapters/: optional engine integrations
- docs/INTEGRATIONS.md: upstream project and license register
- tests/: regression tests

## Calculation integrity
Every result must record source engine/version, birth time and timezone, coordinates, zodiac, ayanamsa, house system, ephemeris source, settings, and warnings. Never silently assume a timezone or combine engines with different conventions without documenting differences.

This is a computational/research tool. It does not claim that astrological interpretations are scientifically validated.

## License
Original code in this repository is MIT licensed. This does not relicense third-party engines, datasets, or documentation. See LICENSE and docs/INTEGRATIONS.md.
