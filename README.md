# Astrology Intelligence Engine

A modular research and calculation platform for Vedic astrology, Western astrology, ephemeris data, and numerology.

This repository is the application layer. Calculation engines are kept behind adapters so each upstream project can be evaluated, upgraded, replaced, and license-audited independently.

## What it does
- Numerology (no dependencies): Moolank, Bhagyank, Chaldean Namank (compound and reduced), Pythagorean name number, Lo Shu grid with missing/repeated numbers and planes, personal year
- Kundli (optional `vedic` extra, MIT): lagna, planets with sign, degree, house, nakshatra and pada, panchanga, Vimshottari mahadashas, divisional charts D2-D60. Runs offline.
- Cross-check engine (optional `agpl` extra): Swiss Ephemeris with Lahiri ayanamsa
- Engine-neutral birth data and result models. Every result records engine, version, license, ayanamsa, house system, ephemeris and warnings.
- No upstream source copied. The core installs with no third-party dependency.

## Quick start
Requires Python 3.11 or newer.

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -e ".[dev]"            # numerology only
    python -m pip install -e ".[dev,vedic]"      # + Kundli
    python -m pip install -e ".[dev,vedic,agpl]" # + Swiss Ephemeris cross-check
    pytest

Command line:

    astro-engine numerology --name "Suraaj Jaiswal" --dob 1990-05-14 --year 2027
    astro-engine kundli --name Test --dob 2000-01-01 --time 12:00 \
        --lat 28.6139 --lon 77.2090 --tz Asia/Kolkata --place "New Delhi"
    astro-engine report ...        # numerology + kundli together
    astro-engine kundli ... --engine swisseph --json   # --tz also accepts +05:30

Python:

    from datetime import date
    from astrology_engine import numerology as num
    from astrology_engine.adapters import get_adapter
    from astrology_engine.models import BirthData

    print(num.numerology_report("Suraaj Jaiswal", date(1990, 5, 14)))
    print(num.lo_shu_grid(date(1990, 5, 14)).render())

    birth = BirthData("2000-01-01T12:00", "Asia/Kolkata", 28.6139, 77.2090, place_name="New Delhi")
    chart = get_adapter("jyotishganit").calculate_chart(birth, name="Test").to_dict()

## Numerology conventions
- Moolank: birth day reduced to one digit
- Bhagyank: all digits of DD MM YYYY, reduced to one digit (no master numbers)
- Chaldean: letters 1-8, 9 never assigned. `chaldean_name_number()` returns the compound total, `namank()` the reduced digit
- Lo Shu: date digits (zeros dropped) + Bhagyank + Moolank when the day is 11-31 and not 20/30. Both additions can be turned off.
- Number to planet: 1 Sun, 2 Moon, 3 Jupiter, 4 Rahu, 5 Mercury, 6 Venus, 7 Ketu, 8 Saturn, 9 Mars

## Structure
- src/astrology_engine/models.py: normalized birth and result models (timezone never assumed)
- src/astrology_engine/numerology.py: standalone numerology
- src/astrology_engine/adapters/: optional engine integrations (jyotishganit.py, swisseph_adapter.py). Chart results keep the full upstream JSON in `data` plus an engine-neutral `data["normalized"]` summary
- src/astrology_engine/__main__.py: command line
- docs/INTEGRATIONS.md: upstream project and license register, with test status
- tests/: regression tests

## Calculation integrity
Every result must record source engine/version, birth time and timezone, coordinates, zodiac, ayanamsa, house system, ephemeris source, settings, and warnings. Never silently assume a timezone or combine engines with different conventions without documenting differences.

This is a computational/research tool. It does not claim that astrological interpretations are scientifically validated.

## License
Original code in this repository is MIT licensed. This does not relicense third-party engines, datasets, or documentation. See LICENSE and docs/INTEGRATIONS.md.
