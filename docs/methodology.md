# Measurement and source assessment

The [OWID compact catalog](https://docs.owid.io/projects/etl/api/covid/) combines differently timed series. The [manifest](manifest.json) records the dataset version, file digest, units, attribution, licenses and UTC file arrival time. For local overrides this timestamp is the file modification time. The [WHO dashboard](https://data.who.int/dashboards/covid19/data) supplies context only. Its daily reporting requirement ended in August 2023. No WHO records were appended.

The [profile](profile.csv) covers all source columns. [Grain and latest dates](grain.csv) describe populated observations separately for every entity and indicator. A missing combination has no observations. [Missingness](missingness.csv) is a fraction of all source rows in each year. In 2021, 3.35% of death fields were blank versus 86.40% of hospital fields. This makes deaths the primary comparison and hospital occupancy a separate coverage question. India has no usable hospital observation in this file. The last raw date is a dataset boundary only.

![Share populated](coverage.png)

## Cleaning audit

643,812 country-date or aggregate-date records entered and 643,812 survived parsing. There were zero exact duplicates, zero conflicting keys, zero unmapped records, zero numeric/date parse errors and zero negative incident values in the raw fields used. A header-only exceptions CSV is the correct outcome. A flagged hospital gap in Excel describes absence rather than an invalid value. The process retains the untouched CSV and metadata and logs malformed numeric fields as missing. Identical business rows are deduplicated after full-record comparison. All conflicting key variants and invalid dates are quarantined. Numeric errors suppress the affected observation. Negative corrections are preserved with their sign.

[Geography register](geographies.csv) uses OWID names and continent, the ISO register via pycountry and explicit territory and special-area lists. This analytical convention counts 196 country series, including Taiwan, Palestine and Vatican City. It excludes 41 territories or dependencies, 11 aggregates, 6 regions, 5 subnational series, 2 other areas and World. This is an operational reporting definition. Geography assignments and border shapes do not express a political position. Small countries may lack geometry on the simplified map. The table is definitive.

## Dictionary

|Source|Output|Meaning|
|---|---|---|
|country, code, continent|country, code, continent, numeric|Display name, stable country code, region and ISO map ID|
|date|week|Sunday ending a non-overlapping Monday–Sunday week|
|new_cases, new_deaths|cases, deaths|Separate sums of seven populated daily incident counts. A missing day makes that flow null for the week.|
|population|population|People in OWID's fixed 2022 reference, selected in [compact.py](https://github.com/owid/etl/blob/master/etl/steps/data/garden/covid/latest/compact.py)|
|people_fully_vaccinated|vaccinated, vaccinatedAge|Last observed original protocol completion count and age in days at Sunday. Display only through 28 days.|
|hosp_patients|hospital, hospitalAge|Latest occupancy stock and age in days. Display only within the week, age 0–6.|
|derived|known, insideYear, paired|1 for Sunday before August 2023, all seven days in the same year, and both flows complete respectively|
|derived|revisions|Days with a negative value in either flow, not a count of people|
|derived|coverage|Paired weeks divided by expected complete weeks|
|derived|rate|Reported deaths or cases divided by the positive reference population times one million|
|derived|shift|Descending dense total rank less dense rate rank on unrounded values|

The Sunday spine has 362 weeks per country, or 70,952 rows. A range includes only weeks wholly inside it. Calendar years omit boundary weeks, while a custom range spanning New Year can include them. Calendar 2021 gives 4 January to 26 December. No rolling sums or cumulative totals are added. Weekly indicators remain null across gaps and observed zeros remain zero. The public export retains older snapshot candidates with age for audit. Only fresh values appear as rates or stocks. The last full Sunday, rather than any trailing partial week, determines freshness. A 28-day limit accommodates intermittent vaccination updates. Occupancy can change rapidly, so only within-week observations qualify.

## Eligibility and interpretation

The default threshold is 90% paired weeks and a positive period case total as evidence of activity, plus a positive population. Values are summed separately over complete weeks per flow. Six countries pass at 90% but fail at 100% in 2021. Data availability is an imperfect proxy for reporting. A full zero run can reflect missing surveillance. Later populated daily rows can represent batched weekly updates. Rankings stop when any selected week has uncertain cadence. 2026 is partial. No interpolation, annualization or modelled underreporting correction is applied. Negative daily corrections may be suppressed upstream by OWID, so zero flagged days does not rule out revisions.

The main chart sums only weeks where every eligible country has that flow. Its total above the chart includes all available complete indicator weeks. The India comparison uses common paired weeks only. Rates across countries use summed counts over summed populations. Rank ties skip no numbers. Alphabetical order breaks display ties only. Small denominators increase instability. Differences in testing, demographics, definitions and reporting delays limit interpretation. Neither occupancy nor vaccination coverage measures capacity, treatment effects or policy success. This project provides historical descriptive analysis only.

## Attribution

WHO COVID-19 Dashboard, Our World in Data and official national providers via OWID, population from various sources via OWID. The five selected fields carry [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) in the downloaded metadata. Changes include filtering, aggregation, ranks, age checks and ratios. [Natural Earth](https://www.naturalearthdata.com/) public-domain country outlines via world-atlas 2.0.2. No proprietary dashboard embed or external database connection is required.
