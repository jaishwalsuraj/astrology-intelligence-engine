import pytest
from astrology_engine.numerology import chaldean_name_number, pythagorean_name_number


def test_pythagorean_name_number():
    assert pythagorean_name_number("Suraaj Jaiswal") == 1


def test_chaldean_name_number():
    assert chaldean_name_number("Suraaj Jaiswal") == 29


def test_rejects_names_without_letters():
    with pytest.raises(ValueError):
        pythagorean_name_number("123 !")
