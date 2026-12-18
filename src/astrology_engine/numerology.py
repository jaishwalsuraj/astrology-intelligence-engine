"""Dependency-free numerology: Vedic (Ank Jyotish), Chaldean, Pythagorean, Lo Shu.

These are calculations of a traditional system, not scientific measurements.

Conventions used here (they vary between schools, so each is explicit):
- Moolank (psychic / driver number): birth day reduced to one digit.
- Bhagyank (destiny / conductor number): all digits of DD MM YYYY added, reduced
  to one digit. Master numbers are not kept (Vedic practice).
- Chaldean name number (Namank): letters 1-8, 9 is never assigned. The compound
  total is kept because Chaldean readings use it.
- Pythagorean name number: letters 1-9 in sequence. Master numbers 11/22/33 can be
  kept with keep_master=True.
- Lo Shu grid: digits of the full date (zeros dropped), plus Bhagyank, plus
  Moolank when the birth day is 11-31 and not 20 or 30 (for single-digit days and
  10/20/30 the driver digit is already in the date). Both additions can be
  switched off.
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass, field
from datetime import date

CHALDEAN: dict[str, int] = {
    "A": 1, "I": 1, "J": 1, "Q": 1, "Y": 1,
    "B": 2, "K": 2, "R": 2,
    "C": 3, "G": 3, "L": 3, "S": 3,
    "D": 4, "M": 4, "T": 4,
    "E": 5, "H": 5, "N": 5, "X": 5,
    "U": 6, "V": 6, "W": 6,
    "O": 7, "Z": 7,
    "F": 8, "P": 8,
}

PYTHAGOREAN: dict[str, int] = {
    chr(ord("A") + i): (i % 9) + 1 for i in range(26)
}

PLANETS: dict[int, str] = {
    1: "Sun (Surya)",
    2: "Moon (Chandra)",
    3: "Jupiter (Guru)",
    4: "Rahu",
    5: "Mercury (Budh)",
    6: "Venus (Shukra)",
    7: "Ketu",
    8: "Saturn (Shani)",
    9: "Mars (Mangal)",
}

# Short traditional keywords per number, for labels only.
KEYWORDS: dict[int, str] = {
    1: "leadership, independence, authority",
    2: "sensitivity, cooperation, imagination",
    3: "wisdom, teaching, expansion",
    4: "unconventional thinking, sudden change, hard work",
    5: "communication, business, adaptability",
    6: "love, beauty, comfort, responsibility",
    7: "spirituality, research, intuition",
    8: "discipline, delay then reward, justice",
    9: "energy, courage, action",
}

LO_SHU_LAYOUT: tuple[tuple[int, int, int], ...] = (
    (4, 9, 2),
    (3, 5, 7),
    (8, 1, 6),
)

LO_SHU_PLANES: dict[str, tuple[int, int, int]] = {
    "Mental plane (4-9-2)": (4, 9, 2),
    "Emotional plane (3-5-7)": (3, 5, 7),
    "Practical plane (8-1-6)": (8, 1, 6),
    "Thought plane (4-3-8)": (4, 3, 8),
    "Will plane (9-5-1)": (9, 5, 1),
    "Action plane (2-7-6)": (2, 7, 6),
    "Golden / Raj Yog (4-5-6)": (4, 5, 6),
    "Silver (2-5-8)": (2, 5, 8),
}

MASTER_NUMBERS = (11, 22, 33)


def digit_sum(n: int) -> int:
    return sum(int(d) for d in str(abs(n)))


def reduce_number(n: int, keep_master: bool = False) -> int:
    """Add digits until one digit is left (or a master number, if kept)."""
    if n < 0:
        raise ValueError("numerology works on non-negative numbers")
    while n > 9:
        if keep_master and n in MASTER_NUMBERS:
            return n
        n = digit_sum(n)
    return n


def _letters(name: str) -> list[str]:
    """Upper-case A-Z letters only. Accents are stripped (e.g. 'é' -> 'E')."""
    plain = unicodedata.normalize("NFKD", name)
    plain = "".join(c for c in plain if not unicodedata.combining(c))
    letters = [c for c in plain.upper() if "A" <= c <= "Z"]
    if not letters:
        raise ValueError(
            "name must contain at least one A-Z letter "
            "(write it in English letters, as the person signs it)"
        )
    return letters


@dataclass(frozen=True)
class NameNumber:
    system: str
    name: str
    letter_values: tuple[tuple[str, int], ...]
    compound: int
    number: int

    @property
    def planet(self) -> str:
        return PLANETS.get(self.number, "")


def chaldean_breakdown(name: str) -> NameNumber:
    """Chaldean value of every letter, the compound total and the reduced number."""
    values = tuple((c, CHALDEAN[c]) for c in _letters(name))
    total = sum(v for _, v in values)
    return NameNumber("chaldean", name, values, total, reduce_number(total))


def pythagorean_breakdown(name: str, keep_master: bool = False) -> NameNumber:
    values = tuple((c, PYTHAGOREAN[c]) for c in _letters(name))
    total = sum(v for _, v in values)
    return NameNumber("pythagorean", name, values, total, reduce_number(total, keep_master))


def pythagorean_name_number(name: str, keep_master: bool = False) -> int:
    """Pythagorean name number, reduced to one digit (or 11/22/33 if keep_master)."""
    return pythagorean_breakdown(name, keep_master).number


def chaldean_name_number(name: str) -> int:
    """Chaldean compound total (not reduced). Chaldean readings use the compound."""
    return chaldean_breakdown(name).compound


def namank(name: str) -> int:
    """Chaldean name number reduced to one digit (Vedic Namank)."""
    return chaldean_breakdown(name).number


def moolank(dob: date) -> int:
    """Driver / psychic number: the birth day reduced to one digit."""
    return reduce_number(dob.day)


def bhagyank(dob: date) -> int:
    """Conductor / destiny number: every digit of DD MM YYYY, reduced to one digit."""
    return reduce_number(digit_sum(int(dob.strftime("%d%m%Y"))))


def _moolank_already_in_date(day: int) -> bool:
    return day <= 9 or day in (10, 20, 30)


@dataclass
class LoShuGrid:
    dob: date
    counts: dict[int, int]
    added: list[str] = field(default_factory=list)

    @property
    def present(self) -> list[int]:
        return [n for n in range(1, 10) if self.counts[n] > 0]

    @property
    def missing(self) -> list[int]:
        return [n for n in range(1, 10) if self.counts[n] == 0]

    @property
    def repeated(self) -> dict[int, int]:
        return {n: c for n, c in self.counts.items() if c > 1}

    @property
    def complete_planes(self) -> list[str]:
        return [
            label
            for label, nums in LO_SHU_PLANES.items()
            if all(self.counts[n] > 0 for n in nums)
        ]

    @property
    def empty_planes(self) -> list[str]:
        return [
            label
            for label, nums in LO_SHU_PLANES.items()
            if all(self.counts[n] == 0 for n in nums)
        ]

    def rows(self) -> list[list[str]]:
        """Grid cells as strings, e.g. '11' when 1 appears twice, '' when missing."""
        return [[str(n) * self.counts[n] for n in row] for row in LO_SHU_LAYOUT]

    def render(self) -> str:
        width = max(3, *(len(cell) for row in self.rows() for cell in row))
        line = "+" + "+".join("-" * (width + 2) for _ in range(3)) + "+"
        out = [line]
        for row in self.rows():
            out.append("| " + " | ".join(cell.center(width) for cell in row) + " |")
            out.append(line)
        return "\n".join(out)


def lo_shu_grid(dob: date, add_bhagyank: bool = True, add_moolank: bool = True) -> LoShuGrid:
    digits = [int(d) for d in dob.strftime("%d%m%Y") if d != "0"]
    added: list[str] = []
    if add_bhagyank:
        digits.append(bhagyank(dob))
        added.append(f"Bhagyank {bhagyank(dob)}")
    if add_moolank and not _moolank_already_in_date(dob.day):
        digits.append(moolank(dob))
        added.append(f"Moolank {moolank(dob)}")
    counts = {n: 0 for n in range(1, 10)}
    for d in digits:
        counts[d] += 1
    return LoShuGrid(dob=dob, counts=counts, added=added)


def personal_year(dob: date, year: int) -> int:
    """Personal year number: birth day + birth month + the given year, reduced."""
    return reduce_number(digit_sum(dob.day) + digit_sum(dob.month) + digit_sum(year))


def numerology_report(name: str, dob: date, year: int | None = None) -> dict:
    """All core numbers for one person, as plain data."""
    m, b = moolank(dob), bhagyank(dob)
    ch = chaldean_breakdown(name)
    py = pythagorean_breakdown(name, keep_master=True)
    grid = lo_shu_grid(dob)
    report = {
        "name": name,
        "dob": dob.isoformat(),
        "moolank": {"number": m, "planet": PLANETS[m], "keywords": KEYWORDS[m]},
        "bhagyank": {"number": b, "planet": PLANETS[b], "keywords": KEYWORDS[b]},
        "namank_chaldean": {
            "compound": ch.compound,
            "number": ch.number,
            "planet": ch.planet,
            "matches_moolank": ch.number == m,
            "matches_bhagyank": ch.number == b,
        },
        "name_number_pythagorean": {"compound": py.compound, "number": py.number},
        "lo_shu": {
            "grid": grid.rows(),
            "present": grid.present,
            "missing": grid.missing,
            "repeated": grid.repeated,
            "complete_planes": grid.complete_planes,
            "empty_planes": grid.empty_planes,
            "added_to_grid": grid.added,
        },
    }
    if year is not None:
        report["personal_year"] = {"year": year, "number": personal_year(dob, year)}
    return report
