# COVID-19 Atlas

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

1. Review tracked files with git status and git ls-files. Never add data/raw, the virtual environment, SQL credentials or .pbi caches. The app needs public/data, public/downloads and the root package lock. The project includes its own Git repository.
2. After authorizing publication, create an empty GitHub repository named covid19-atlas if available. For GitHub CLI run the commands below. Choose private visibility for review.
3. In Vercel choose Add New → Project, import that repository, select its root, use the Next.js preset, npm ci and npm run build. Leave output directory at the framework default. No environment secrets are needed. For a preview without a Git import use the CLI steps below from the same root. Choose a new project and avoid linking an unrelated site.
4. Verify all seven routes, assets, CSV, copied links and responsive views on the assigned preview. Approve production separately. To update an imported repository push reviewed changes on a feature branch and inspect its preview before merging.

```powershell
gh auth login
gh repo create covid19-atlas --private --source=. --remote=origin --push
npx vercel login
npx vercel link --project covid19-atlas
npx vercel deploy
```

No repository or deployment URL is claimed. Add the verified repository link to the Project page after publication.

## Credits

[OWID compact data and definitions](https://docs.owid.io/projects/etl/api/covid/), [WHO reporting context](https://data.who.int/dashboards/covid19/data), official providers via OWID and OWID population. Selected series are adapted under CC BY 4.0. See [methodology](docs/methodology.md) for the transformation and map credits.
