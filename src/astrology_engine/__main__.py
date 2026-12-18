"""Command line.

  python -m astrology_engine numerology --name "Suraaj Jaiswal" --dob 1990-05-14
  python -m astrology_engine kundli --name Test --dob 2000-01-01 --time 12:00 \\
      --lat 28.6139 --lon 77.2090 --tz Asia/Kolkata --place "New Delhi"
  python -m astrology_engine report ...   (numerology + kundli together)

Add --json for machine-readable output.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, time

from astrology_engine import numerology as num
from astrology_engine.adapters import EngineNotInstalledError, get_adapter
from astrology_engine.models import BirthData


def _date(s: str) -> date:
    return date.fromisoformat(s)


def _birth(args: argparse.Namespace) -> BirthData:
    return BirthData(
        local_datetime=f"{args.dob.isoformat()}T{time.fromisoformat(args.time).isoformat()}",
        timezone=args.tz,
        latitude=args.lat,
        longitude=args.lon,
        place_name=args.place or None,
    )


def _print_numerology(r: dict, grid: num.LoShuGrid) -> None:
    print(f"\nNUMEROLOGY: {r['name']}  (DOB {r['dob']})")
    for key, label in (("moolank", "Moolank"), ("bhagyank", "Bhagyank")):
        v = r[key]
        print(f"  {label:<10} {v['number']}  {v['planet']}  ({v['keywords']})")
    n = r["namank_chaldean"]
    print(f"  Namank     {n['compound']} -> {n['number']}  {n['planet']}  (Chaldean)")
    print(
        f"  Pythagorean name number {r['name_number_pythagorean']['compound']} -> "
        f"{r['name_number_pythagorean']['number']}"
    )
    if "personal_year" in r:
        p = r["personal_year"]
        print(f"  Personal year {p['year']}: {p['number']}")
    print("\n  Lo Shu grid:")
    print("  " + grid.render().replace("\n", "\n  "))
    ls = r["lo_shu"]
    print(f"  Added to grid: {', '.join(ls['added_to_grid']) or 'nothing'}")
    print(f"  Missing: {ls['missing'] or 'none'}")
    print(f"  Repeated: {ls['repeated'] or 'none'}")
    print(f"  Complete planes: {', '.join(ls['complete_planes']) or 'none'}")


def _print_kundli(result: dict) -> None:
    d, m = result["data"]["normalized"], result["metadata"]
    print(f"\nKUNDLI ({m['engine']} {m['engine_version']}, {m['settings'].get('license')})")
    print(f"  Ayanamsa: {m['ayanamsa']}")
    lg = d["lagna"]
    print(f"  Lagna: {lg['sign']} {lg['degree']:.2f}  {lg['nakshatra']} pada {lg['pada']}")
    for p in d["planets"]:
        house = f"H{p['house']}" if "house" in p else ""
        print(
            f"  {p['planet']:<8} {p['sign']:<12} {p['degree']:6.2f}  "
            f"{p['nakshatra']:<18} pada {p['pada']}  {house}"
        )
    if "panchanga" in d:
        pc = d["panchanga"]
        print(
            f"  Panchanga: {pc['vaara']}, {pc['tithi']}, {pc['nakshatra']}, "
            f"yoga {pc['yoga']}, karana {pc['karana']}"
        )
    if d.get("mahadashas"):
        print("  Vimshottari mahadashas:")
        for m in d["mahadashas"]:
            print(f"    {m['lord']:<8} {m['start'][:10]} to {m['end'][:10]}")
    for w in m["warnings"]:
        print(f"  Note: {w}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="astrology_engine")
    sub = parser.add_subparsers(dest="command", required=True)
    for cmd in ("numerology", "kundli", "report"):
        p = sub.add_parser(cmd)
        p.add_argument("--name", required=True)
        p.add_argument("--dob", required=True, type=_date, help="YYYY-MM-DD")
        p.add_argument("--json", action="store_true")
        if cmd == "numerology":
            p.add_argument("--year", type=int, help="also give the personal year number")
        else:
            p.add_argument("--time", required=True, help="24h HH:MM local time")
            p.add_argument("--lat", required=True, type=float)
            p.add_argument("--lon", required=True, type=float)
            p.add_argument(
                "--tz", required=True, help="IANA timezone (Asia/Kolkata) or offset (+05:30)"
            )
            p.add_argument("--place", default="")
            p.add_argument("--engine", default="jyotishganit", help="jyotishganit or swisseph")

    args = parser.parse_args(argv)
    out: dict = {}

    if args.command in ("numerology", "report"):
        out["numerology"] = num.numerology_report(args.name, args.dob, getattr(args, "year", None))

    if args.command in ("kundli", "report"):
        try:
            out["kundli"] = (
                get_adapter(args.engine).calculate_chart(_birth(args), name=args.name).to_dict()
            )
        except EngineNotInstalledError as exc:
            print(exc, file=sys.stderr)
            return 2

    if args.json:
        print(json.dumps(out, indent=2, default=str))
    else:
        if "numerology" in out:
            _print_numerology(out["numerology"], num.lo_shu_grid(args.dob))
        if "kundli" in out:
            _print_kundli(out["kundli"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
