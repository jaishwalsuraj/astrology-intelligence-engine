"""Dependency-free name-number utilities; these are not scientific measurements."""
import re

_PYTHAGOREAN = {
    letter: number
    for number, letters in enumerate(("", "AJS", "BKT", "CLU", "DMV", "ENW", "FOX", "GPY", "HQZ", "IR"))
    if number
    for letter in letters
}
_CHALDEAN_GROUPS = {
    1: "AIJQY", 2: "BKR", 3: "CGLS", 4: "DMT",
    5: "EHNX", 6: "UVW", 7: "OZ", 8: "FP",
}
_CHALDEAN = {
    letter: number
    for number, letters in _CHALDEAN_GROUPS.items()
    for letter in letters
}


def _letters(name: str) -> str:
    return re.sub(r"[^A-Z]", "", name.upper())


def _reduce(number: int) -> int:
    while number > 9:
        number = sum(int(digit) for digit in str(number))
    return number


def pythagorean_name_number(name: str) -> int:
    letters = _letters(name)
    if not letters:
        raise ValueError("name must contain at least one A-Z letter")
    return _reduce(sum(_PYTHAGOREAN[letter] for letter in letters))


def chaldean_name_number(name: str) -> int:
    letters = _letters(name)
    if not letters:
        raise ValueError("name must contain at least one A-Z letter")
    return sum(_CHALDEAN[letter] for letter in letters)
