from datetime import date

import pytest

from astrology_engine import numerology as num
from astrology_engine.numerology import chaldean_name_number, pythagorean_name_number


def test_pythagorean_name_number():
    # S1 U3 R9 A1 A1 J1 = 16 ; J1 A1 I9 S1 W5 A1 L3 = 21 ; total 37 -> 10 -> 1
    assert pythagorean_name_number("Suraaj Jaiswal") == 1


def test_chaldean_name_number():
    # S3 U6 R2 A1 A1 J1 = 14 ; J1 A1 I1 S3 W6 A1 L3 = 16 ; compound 30
    assert chaldean_name_number("Suraaj Jaiswal") == 30


def test_rejects_names_without_letters():
    with pytest.raises(ValueError):
        pythagorean_name_number("123 !")


def test_reduce_number():
    assert num.reduce_number(29) == 2
    assert num.reduce_number(9) == 9
    assert num.reduce_number(0) == 0
    assert num.reduce_number(29, keep_master=True) == 11
    assert num.reduce_number(38, keep_master=True) == 11  # 38 -> 11, kept
    with pytest.raises(ValueError):
        num.reduce_number(-1)


@pytest.mark.parametrize(
    "dob, moolank, bhagyank",
    [
        (date(1990, 5, 14), 5, 2),   # 1+4=5 ; 1+4+0+5+1+9+9+0=29 -> 2
        (date(2000, 1, 1), 1, 4),    # 1 ; 0+1+0+1+2+0+0+0=4
        (date(1987, 12, 31), 4, 5),  # 3+1=4 ; 3+1+1+2+1+9+8+7=32 -> 5
        (date(1969, 10, 9), 9, 8),   # 9 ; 0+9+1+0+1+9+6+9=35 -> 8
    ],
)
def test_moolank_bhagyank(dob, moolank, bhagyank):
    assert num.moolank(dob) == moolank
    assert num.bhagyank(dob) == bhagyank


def test_chaldean_table_never_uses_nine():
    assert set(num.CHALDEAN.values()) == set(range(1, 9))
    assert len(num.CHALDEAN) == 26


def test_chaldean_breakdown_and_namank():
    r = num.chaldean_breakdown("Suraaj Jaiswal")
    assert r.compound == 30 and r.number == 3
    assert r.planet.startswith("Jupiter")
    assert num.namank("Suraaj Jaiswal") == 3


def test_pythagorean_master_number():
    # I9 + B2 = 11: kept only when asked
    assert pythagorean_name_number("Ib") == 2
    assert pythagorean_name_number("Ib", keep_master=True) == 11


def test_name_cleaning():
    assert num.chaldean_name_number("  josé  o'neil ") == num.chaldean_name_number("JOSEONEIL")
    with pytest.raises(ValueError):
        num.chaldean_name_number("सूरज")


def test_lo_shu_with_driver_added():
    # 14-05-1990 digits: 1,4,5,1,9,9 + Bhagyank 2 + Moolank 5 (day 14)
    g = num.lo_shu_grid(date(1990, 5, 14))
    assert g.counts == {1: 2, 2: 1, 3: 0, 4: 1, 5: 2, 6: 0, 7: 0, 8: 0, 9: 2}
    assert g.missing == [3, 6, 7, 8]
    assert g.repeated == {1: 2, 5: 2, 9: 2}
    assert "Mental plane (4-9-2)" in g.complete_planes
    assert g.rows()[0] == ["4", "99", "2"]


def test_lo_shu_single_digit_day_skips_driver():
    # 01-01-2000: digits 1,1,2 + Bhagyank 4 ; Moolank 1 already in date
    g = num.lo_shu_grid(date(2000, 1, 1))
    assert g.counts[1] == 2 and g.counts[2] == 1 and g.counts[4] == 1
    assert g.added == ["Bhagyank 4"]


def test_lo_shu_day_twenty_skips_driver():
    g = num.lo_shu_grid(date(1995, 3, 20))
    assert not any(a.startswith("Moolank") for a in g.added)


def test_lo_shu_raw_date_only():
    g = num.lo_shu_grid(date(1990, 5, 14), add_bhagyank=False, add_moolank=False)
    assert sum(g.counts.values()) == 6


def test_personal_year():
    # 14 May: 1+4 + 5 + (2+0+2+7) = 21 -> 3
    assert num.personal_year(date(1990, 5, 14), 2027) == 3


def test_report_shape():
    r = num.numerology_report("Suraaj Jaiswal", date(1990, 5, 14), year=2027)
    assert r["moolank"]["number"] == 5
    assert r["bhagyank"]["number"] == 2
    assert r["namank_chaldean"]["number"] == 3
    assert r["personal_year"]["number"] == 3
    assert r["lo_shu"]["missing"] == [3, 6, 7, 8]
