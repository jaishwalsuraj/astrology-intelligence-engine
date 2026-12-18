# Integration and license register

Engineering triage only, not legal advice. Verify the current upstream LICENSE, release/tag, transitive dependencies, bundled data, and service/API terms before adding a dependency.

| Project | Role | Findings so far | Decision |
|---|---|---|---|
| VedAstro Python | Vedic chart/Panchanga/Dasha API | Confirmed: pure API client, every call goes to vedastro.zaishi.net; no local engine | Optional remote adapter; verify API terms |
| VedAstro MCP Server | MCP interface | README says adapter calls the VedAstro API; free tier documents rate limits | Separate service/process |
| northtara/jyotishganit | Vedic calculations | MIT confirmed (package metadata). Deps: numpy, pandas, skyfield (all permissive). Ayanamsa is True Chitra Paksha. First run downloads DE421 and the Hipparcos catalogue; adapter supplies both offline (skyfield-data + built-in Spica values, flagged in warnings) | **Adopted** as `JyotishganitAdapter`, `vedic` extra, pinned 0.1.7 |
| jyotisham/jyotisha | Jyotisha tools/data | MIT confirmed. Installs and runs on Python 3.13, but pulls Flask, Discord and Telegram bot libraries | Defer; jyotishganit already covers daily panchanga |
| vedika-io/xalen-ephemeris | Ephemeris | Apache-2.0 confirmed (optional paid tier only adds warranty/support/NOTICE waiver). Rust workspace builds; `basic_chart` example runs | Candidate backend; validate Python API and accuracy fixtures |
| CNWU16/vedic-astro-skills | Agent workflows | AGPL-3.0 code, plus a COMMERCIAL_NOTICE: prompt files are personal/non-commercial only without written permission. Depends on PyJHora 4.8.6 (AGPL-3.0). Runs in its own venv | Keep isolated from MIT core; never use in paid services without permission |
| flatangle/flatlib | Western astrology | Original repo explicitly says deprecated and archived, points to PyAstra | Do not use as production dependency |
| diliprk/flatlib | Western/sidereal fork | Maintenance and license not verified | Defer |

| astrorigin/pyswisseph + aloistr/swisseph | Swiss Ephemeris | AGPL-3.0 (pyswisseph 2.10.3.2); Swiss Ephemeris is dual AGPL / paid Astrodienst professional license | **Adopted** as optional `SwissEphemerisAdapter` (Lahiri cross-check), `agpl` extra only, never in default install |
| g-battaglia/kerykeion | Western + sidereal | AGPL-3.0. v6 works in Lahiri mode with nakshatras (`AstrologicalSubjectFactory.from_birth_data`) | Defer; AGPL |
| theriftlab/immanuel-python | Western | AGPL-3.0. Works | Defer; AGPL |
| teal33t/jyotish-api | REST service | GPL-3.0. PHP/Symfony + Docker | Defer; separate service if ever used |
| evoluteur/motivational-numerology | Numerology web page | AGPL-3.0. Pythagorean only | Not needed; own numerology module covers it |
| naturalstupid/PyJHora | Deep Vedic engine | AGPL-3.0 (4.8.6) | Candidate optional AGPL adapter |

## Not yet verified
Exact transitive dependency licenses for xalen-ephemeris crates and VedAstro API service terms.

## Integration rules
1. Keep core dependencies empty.
2. Put each engine behind a dedicated adapter or isolated service.
3. Pin versions and record source URL, tag/commit, license identifier, and verification date.
4. Preserve upstream copyright, license, and NOTICE files when redistributing upstream code.
5. A wrapper's license does not change the license of its dependencies or data.
6. Keep GPL/AGPL components out of default installation until distribution implications are reviewed.
7. Record tropical/sidereal zodiac, ayanamsa, house system, geocentric/topocentric mode, node type, timezone database, and ephemeris version.

## First adapter acceptance gate
Inspect the exact upstream LICENSE and manifests at a pinned release; install in an isolated environment; add known-chart fixtures; compare against an independent engine; document supported settings and tolerances; expose provenance and warnings on every result.

## Verification log

**2026-12-18.** Reference chart: 2000-01-01 12:00 Asia/Kolkata, New Delhi (28.6139 N, 77.2090 E).

| Engine | Ayanamsa | Lagna | Sun | Moon |
|---|---|---|---|---|
| jyotishganit 0.1.7 | True Chitra Paksha 23.8360 | Pisces 13.21 | Sagittarius 16.30, Purva Ashadha 1 | Libra 16.73, Swati 4 |
| pyswisseph 2.10.3.2 | Lahiri 23.8571 | Pisces 13.19 | Sagittarius 16.28, Purva Ashadha 1 | Libra, Swati |

Agreement within 0.03 deg, matching the ayanamsa difference. Panchanga (jyotishganit): Saturday, Krishna Ekadashi, Swati, yoga Sukarma, karana Bava. These values are the fixtures in `tests/test_models_and_adapters.py`.
