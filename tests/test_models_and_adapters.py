import pytest

from astrology_engine.adapters import ADAPTERS, get_adapter
from astrology_engine.models import BirthData

DELHI = {"latitude": 28.6139, "longitude": 77.2090, "place_name": "New Delhi"}


def test_timezone_required():
    with pytest.raises(ValueError):
        BirthData("2000-01-01T12:00", "  ", **DELHI)
    with pytest.raises(ValueError):
        BirthData("2000-01-01T12:00", "Mars/Olympus", **DELHI).utc_offset_hours()


def test_iana_timezone_handles_history():
    # India used +06:30 war time in 1943.
    assert BirthData("1943-06-01T12:00", "Asia/Kolkata", **DELHI).utc_offset_hours() == 6.5
    b = BirthData("2000-01-01T12:00", "Asia/Kolkata", **DELHI)
    assert b.utc_offset_hours() == 5.5
    assert (b.utc_datetime().hour, b.utc_datetime().minute) == (6, 30)


def test_fixed_offset_timezone():
    assert BirthData("2000-01-01T12:00", "+05:30", **DELHI).utc_offset_hours() == 5.5
    assert BirthData("2000-01-01T12:00", "-03:30", **DELHI).utc_offset_hours() == -3.5


def test_bad_inputs():
    with pytest.raises(ValueError):
        BirthData("2000-01-01T12:00", "Asia/Kolkata", latitude=95, longitude=0)
    with pytest.raises(ValueError):
        BirthData("2000-01-01T12:00+05:30", "Asia/Kolkata", **DELHI).utc_datetime()


def test_unknown_engine():
    with pytest.raises(ValueError):
        get_adapter("nope")


# Fixture: 1 Jan 2000, 12:00 IST, New Delhi. Checked against two independent engines.
BIRTH = BirthData("2000-01-01T12:00", "Asia/Kolkata", **DELHI)


@pytest.mark.skipif(not ADAPTERS["jyotishganit"]().available(), reason="jyotishganit not installed")
def test_jyotishganit_chart():
    r = get_adapter("jyotishganit").calculate_chart(BIRTH, name="Test").to_dict()
    planets = {p["planet"]: p for p in r["data"]["normalized"]["planets"]}
    assert planets["Sun"]["sign"] == "Sagittarius" and 15.5 < planets["Sun"]["degree"] < 17.0
    assert planets["Moon"]["sign"] == "Libra" and planets["Moon"]["nakshatra"] == "Swati"
    assert r["data"]["normalized"]["lagna"]["sign"] == "Pisces"
    assert r["data"]["normalized"]["panchanga"]["vaara"] == "Saturday"
    assert r["metadata"]["zodiac"] == "sidereal"
    assert r["metadata"]["engine"] == "jyotishganit"
    assert "ayanamsa" in r["data"]  # full upstream JSON is kept alongside the summary


@pytest.mark.skipif(not ADAPTERS["swisseph"]().available(), reason="pyswisseph not installed")
def test_swisseph_matches_reference():
    r = get_adapter("swisseph").calculate_chart(BIRTH).to_dict()
    planets = {p["planet"]: p for p in r["data"]["normalized"]["planets"]}
    assert planets["Sun"]["sign"] == "Sagittarius" and 15.5 < planets["Sun"]["degree"] < 17.0
    assert planets["Moon"]["nakshatra"] == "Swati"
    assert r["data"]["normalized"]["lagna"]["sign"] == "Pisces"
    assert r["metadata"]["ayanamsa"].startswith("Lahiri")
