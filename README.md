# COVID-19 Atlas

[Explore the live atlas](https://covid19-atlas.vercel.app/) · [Rank Explorer](https://covid19-atlas.vercel.app/ranks) · [Technical walkthrough](https://covid19-atlas.vercel.app/project)

**Kartik Gore** · B.Tech in Artificial Intelligence and Data Science

Which countries change position most when reported deaths are divided by population? This historical atlas compares absolute and per-million ranks, tests sensitivity to small countries and shows why reporting gaps matter.

![Overview with India highlighted](docs/overview-1440.png)

## A one-minute read

Over 51 full weeks from 4 January through 26 December 2021, 186 of 196 countries passed the default rules. San Marino rose from rank 172 to 44. Pakistan fell from 32 to 139. India moved from 3 to 109 with 330,247 deaths, or 231.68 per million. With a one-million population floor, Trinidad and Tobago led upward moves at 70 places. Explore the [ranking extract](docs/rankings.csv), [sensitivity check](sql/results/15.csv) and [case study](docs/case-study.md).

The analysis compares reported events. Testing and demographic differences, reporting delays, administrative zeros, revisions and the fixed 2022 population limit interpretation. Rankings stop when a selection reaches the August 2023 reporting change. This is historical analysis only.

![Rank Explorer](docs/ranks-1440.png)

## Architecture

```text
OWID compact CSV + metadata → pandas profile and quarantine → country-week spine
                                  ↓                              ↓
                          Excel sample audit             SQL Server / offline pandas
                                                                 ↓
                                      curated CSV → Power BI   +   yearly JSON → Next.js
```

- [Source assessment, dictionary and assumptions](docs/methodology.md) · [manifest](docs/manifest.json) · [executed EDA](notebooks/EDA.ipynb)
- [Audit workbook](excel/COVID_Data_Audit.xlsx) · [Excel and Power Query instructions](excel/README.md)
- [SQL runbook and measured interpretations](sql/README.md) · [15 queries](sql/03_analysis.sql)
- [Power BI Desktop project](powerbi/Atlas.pbip) · [model, refresh and DAX checks](powerbi/README.md)
- [Verification matrix](docs/reconciliation.csv) · [progress](PROGRESS.md) · [résumé, interview and demo](docs/portfolio.md)

![Power BI Desktop overview](public/downloads/powerbi.jpg)

## Quick start on Windows

Use PowerShell in the repository root. The public data is already generated. Use a supported Node LTS such as 24 for deployment. Local checks ran with Node 26 and installed Google Chrome.

```powershell
npm.cmd ci
npm.cmd run dev
```

Open http://localhost:3000. For the production checks stop dev first, then run the following.

```powershell
npm.cmd run lint
npm.cmd run check
npm.cmd run build
npm.cmd test
npm.cmd start
```

Playwright starts its own local production server on port 3096. Chrome must be installed. Screenshots are written under docs. The app uses Next.js App Router, TypeScript, Tailwind CSS, Recharts, locally bundled fonts and Natural Earth via world-atlas. The seven routes are /, /ranks, /india, /care, /quality, /methodology and /project. app/atlas.tsx controls filters and navigation, lib/metrics.ts recomputes the cohort and app/charts.tsx draws the map, rank chart and time series.

## Rebuild data

Install Python 3.12 and the Windows Python launcher. For SQL mode install SQL Server 2019+ and Microsoft ODBC Driver 18. The initial SQL run requires permission to create the dedicated COVIDAtlas database. No database is needed to run the site.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe python/main.py offline
.\.venv\Scripts\python.exe -m pytest -q tests
```

Offline mode uses cached data/raw/compact.csv and compact.meta.json. The first run downloads them if absent. For a disconnected run supply both files in advance. A local override uses the same stem, e.g. compact.csv with compact.meta.json. Use only the complete licensed compact series. These commands are alternatives.

```powershell
.\.venv\Scripts\python.exe python/main.py offline --csv .\data\raw\compact.csv
$env:ATLAS_SERVER = '.\SQLEXPRESS'
.\.venv\Scripts\python.exe python/main.py sql
.\.venv\Scripts\python.exe python/main.py sql --refresh
```

The entry point runs download, clean, profile_data, transform, build_excel, optionally load_sql, then export_web, validate, notebook, powerbi and package_assets. Keep edited Desktop projects separately because rebuilding regenerates the source definitions. The SQL mode exports the verified database view. Offline mode exports the same pandas schema. Each run resets the manual Desktop status to pending. Repeat Validate.dax and update the evidence after a refresh. Review definition or license changes before redistributing. Update dated findings, regenerate screenshots, rerun tests and build, and review git diff before deploying.

## Example queries

```sql
USE COVIDAtlas;
SELECT TOP (5) country, totalRank, rateRank, totalRank-rateRank AS shift
FROM atlas.Ranked WHERE yr=2021 ORDER BY shift DESC, country;
SELECT continent, SUM(deaths)*1000000.0/NULLIF(SUM(population),0) AS perMillion
FROM atlas.Ranked WHERE yr=2021 GROUP BY continent;
```

## Validation and scope

[Desktop country checks](docs/desktop-check.jpg) and [context checks](docs/desktop-context.jpg) use the portable snapshot. Desktop's SQL connection required a trusted certificate. Python and SQL ran separately with integrated authentication. See [progress](PROGRESS.md) for outstanding checks. The workbook summary uses formulas. Power BI has five visible pages and one hidden detail page. No service embed is used.

## GitHub and Vercel

The [GitHub repository](https://github.com/Kartik-Gore/covid19-atlas) is connected to [COVID-19 Atlas on Vercel](https://covid19-atlas.vercel.app/). Push a feature branch to generate a preview. Check the preview before merging into main, which deploys to production automatically.

Vercel builds the repository root using the Next.js preset, the npm lockfile and npm run build. No environment secrets are required. Keep the local data pipeline directories outside deployment. The site requires public/data and public/downloads. Keep .vercelignore rules for local data anchored to avoid excluding those exports.

To run the browser checks against production from PowerShell, use the following commands. This refreshes the website screenshots in docs.

```powershell
$env:BASE_URL = 'https://covid19-atlas.vercel.app'
node node_modules/@playwright/test/cli.js test
Remove-Item Env:BASE_URL
```

## Credits

[OWID compact data and definitions](https://docs.owid.io/projects/etl/api/covid/), [WHO reporting context](https://data.who.int/dashboards/covid19/data), official providers via OWID and OWID population. Selected series are adapted under CC BY 4.0. See [methodology](docs/methodology.md) for the transformation and map credits.
