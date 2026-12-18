# Integration and license register

Engineering triage only, not legal advice. Verify the current upstream LICENSE, release/tag, transitive dependencies, bundled data, and service/API terms before adding a dependency.

| Project | Role | Findings so far | Decision |
|---|---|---|---|
| VedAstro Python | Vedic chart/Panchanga/Dasha API | README describes a Python client for the VedAstro API; not necessarily a self-contained local engine | Optional remote adapter; verify license and API terms |
| VedAstro MCP Server | MCP interface | README says adapter calls the VedAstro API; free tier documents rate limits | Separate service/process |
| northtara/jyotishganit | Vedic calculations | README advertises MIT and Skyfield/JPL DE421-backed calculations | First local Vedic candidate, pending LICENSE/dependency audit |
| jyotisham/jyotisha | Jyotisha tools/data | Large repository; README points to separate docs | Defer pending packaging, license and Python compatibility review |
| vedika-io/xalen-ephemeris | Ephemeris | README identifies Apache-2.0 and Rust/Python/WASM interfaces | Candidate backend; validate Python API and accuracy fixtures |
| CNWU16/vedic-astro-skills | Agent workflows | README identifies AGPL-3.0 | Keep isolated from MIT core pending copyleft review |
| flatangle/flatlib | Western astrology | Original repo explicitly says deprecated and archived, points to PyAstra | Do not use as production dependency |
| diliprk/flatlib | Western/sidereal fork | Maintenance and license not verified | Defer |

## Not yet verified
Kerykeion, Immanuel, teal33t/jyotish-api, evoluteur/motivational-numerology, Swiss Ephemeris, and pyswisseph still need exact upstream LICENSE and dependency checks.

Swiss Ephemeris licensing depends on the selected version and distribution model. Do not add it to the default environment until the applicable license is confirmed.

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
