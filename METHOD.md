# Method note

Short form of the published method. The full, current method is at https://seniorlegit.com/data/ and https://seniorlegit.com/nursing-home-harm-citations-by-state/#method; if this note and the site differ, the site is right.

## 1. Collection

`pipeline/collect.py` (in the site repo) downloads 35 bulk CSV files from the CMS Provider Data Catalog with an honest user agent and 10 seconds between requests (the catalog's robots.txt crawl delay). Each file's address, CMS "modified" and "released" dates, bytes and SHA-256 are kept in `data/raw/manifest.json`. Collection for this release: 2026-11-27.

## 2. CMS files used, by table

| Table | CMS file title (as CMS names it) | CMS modified | CMS released |
|---|---|---|---|
| nursing-homes, state table | Provider Information | 2026-10-01 | 2026-10-28 |
| | Health Deficiencies | 2026-10-01 | 2026-10-28 |
| | Fire Safety Deficiencies (not counted in the citation columns) | 2026-10-01 | 2026-10-28 |
| | Penalties | 2026-10-01 | 2026-10-28 |
| | Inspection Dates; Survey Summary; State US Averages; Citation Code Look-up | 2026-10-01 | 2026-10-28 |
| home-health-agencies | Home Health Care Agencies | 2026-09-21 | 2026-10-21 |
| | Home Health Care - Patient Survey (HHCAHPS) 2025Q2 to 2026Q1 | 2026-09-16 | 2026-10-21 |
| hospices | Hospice - General Information; Hospice - Provider Data; Provider CAHPS Hospice Survey Data | 2026-11-05 | 2026-11-20 |
| dialysis-centers | Dialysis Facility - Listing by Facility | 2026-10-22 | 2026-10-28 |
| | Patient survey (ICH CAHPS) - Facility | 2026-10-06 | 2026-10-28 |
| inpatient-rehabilitation-facilities | Inpatient Rehabilitation Facility - General Information / Provider Data | 2026-08-12 / 2026-09-11 | 2026-09-23 |
| long-term-care-hospitals | Long-Term Care Hospital - General Information / Provider Data | 2026-08-12 / 2026-09-11 | 2026-09-23 |

The exact download address of every file is in `manifest.json` (`cms_file.url`) and on https://seniorlegit.com/data/.

## 3. Field mapping (nursing homes)

| Column | CMS source |
|---|---|
| `overall_rating`, `health_inspection_rating`, `staffing_rating`, `qm_rating` | Provider Information: the four Five-Star rating columns, unchanged |
| `certified_beds` | Provider Information: Number of Certified Beds |
| `latest_standard_inspection`, `health_citations_latest_cycle` | Inspection cycle 1 (most recent) in Inspection Dates / Survey Summary |
| `health_citations_published` | Count of the home's rows in Health Deficiencies |
| `harm_or_worse_citations` | Rows in Health Deficiencies whose scope and severity code is G, H, I, J, K or L |
| `immediate_jeopardy_citations` | Rows whose code is J, K or L |
| `fines_usd_3y` | Provider Information: Total Amount of Fines in Dollars (equals the sum of the Penalties file for the home) |
| `fines_and_payment_denials_3y` | Provider Information: Number of Fines + Number of Payment Denials |
| `total_nurse_hours_per_resident_day` | Provider Information: Reported Total Nurse Staffing Hours per Resident per Day |
| `nursing_staff_turnover_pct` | Provider Information: Total nursing staff turnover |
| `special_focus_status`, `abuse_icon` | Provider Information: Special Focus Status; Abuse Icon (Y/N) |

Other tables keep CMS's own measure values and categories (risk-standardized rates, star ratings, "better than / no different than / worse than the national rate"), renamed to the column names in README.md. Nothing is re-scored.

## 4. The state table

- Population: every nursing home in Provider Information, and every row of Health Deficiencies for it. That file holds the citations from the inspection cycles CMS currently publishes, including complaint and infection-control inspections. Inspection dates in this release run from 2017-07-13 to 2026-09-23; the span differs by home.
- A home counts as **cited for harm or immediate jeopardy** when at least one health citation has a scope and severity letter from G to L; as **cited for immediate jeopardy** when at least one is J, K or L. Fire safety citations are not counted. Disputed citations and citations for past non-compliance are counted, because CMS publishes them.
- Share = those homes / all homes in the state. A home with no health citation in the file (62 nationally) stays in the denominator as not cited.
- Fines per home = total fines CMS lists for the last three years / all homes.
- Turnover and nurse hours = medians over homes that have a value.
- `pct_homes_last_standard_inspection_over_2_years_ago` = share of homes whose most recent standard inspection CMS flags as more than two years old.
- States and territories with fewer than 10 homes are not listed (their 10 homes are in the national total).
- **Fair reading:** states inspect on different schedules and cite at different rates. The table describes inspection records; it does not rank states by quality of care.

## 5. Checks

`pipeline/verify.py` re-derives the published figures from the raw CMS files by a second route (31 checks) and the build fails if any differ. `build_release.py` in this folder then checks that each release file is a byte-identical copy of the published file, that Parquet and CSV row counts agree, and that README, CITATION.cff, .zenodo.json and the Kaggle metadata carry the same counts and version.

## 6. What empty means

An empty cell means CMS did not publish the value for that provider (not reported, not applicable, or suppressed for a small sample). It never means zero, and it is never filled in or estimated.

## 7. Refresh and versioning

A new version is cut only when CMS publishes new files. The version string is the CMS nursing home file date (`2026-10-01` here). Each new version gets a new Zenodo version (new DOI under the same concept DOI) and a new GitHub tag `v<version>`.
