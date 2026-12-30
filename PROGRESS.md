# COVID-19 Atlas · delivery checks

Snapshot built 30 December 2026. Source records span 1 January 2020 through 13 December 2026.

- [x] 1. Isolated repository with a population-adjusted death ranking question.
- [x] 2. Downloaded compact and metadata. Profiled 61 fields, grain, 262 entities, missingness and licenses. See docs/manifest.json.
- [x] 3. Generated eight Excel sheets. Excel Desktop recalculation returned zero differences for all six sample slices. Formula summary and Power Query function supplied. Optional manual PivotTable and connection setup not executed.
- [x] 4. Built 70,952 country-weeks. Ran the database-free local CSV override separately and executed EDA. Nine pytest checks passed.
- [x] 5. Loaded SQL Server Express through ODBC with Windows integrated authentication. Ran repeat refresh, 15 query batches and web export. Python, SQL and public JSON agreed on all 186 eligible countries for 2021. Counts and dense ranks exact, rate tolerance 0.000001.
- [x] 6. Built five visible PBIR pages plus hidden country detail, 36 visuals and 35 measures. Microsoft schema validation passed for report definition JSON. Opened in Desktop 2.161.851.0, refreshed embedded snapshot, verified DAX totals, three countries, 2022 and 2024 filter contexts, missing hospital data, India peers, synced year and country drill-through. Local evidence in docs/desktop-*.jpg. Rate display tolerance 0.005. No PBIX or public embed.
- [x] 7. Seven Next.js routes built. Chrome checked all routes at widths 375, 768 and 1440, horizontal overflow, rankings, share clipboard, URL reload, population, region, indicator, resets, excluded entities, CSV, matched peers, no-week state, cross-year selection and project downloads. Three suites passed. Local preview HTTP 200 for all seven pages, manifest and PBIP ZIP.
- [x] 8. ESLint, TypeScript and Next.js production build passed. Case study, résumé, demo, LinkedIn draft and interview notes in docs.
- [x] 9. Repository and deployment exclusions configured. Review all source-specific licensing when refreshing.
- [x] 10. Local handoff with setup, refresh and deployment commands.

## Release status

- [ ] Power BI direct SQL refresh needs a trusted certificate. Declined the unencrypted option. The alternative Files connector is parameterized but untested. The default embedded snapshot and independent SQL Server pipeline both ran.
- [x] [GitHub](https://github.com/Kartik-Gore/covid19-atlas) connected to [Vercel production](https://covid19-atlas.vercel.app/). Four live Chrome checks passed across 1440, 768 and 375 px and all 17 data and download files matched the release after text line-ending normalization.
- [ ] No comprehensive screen-reader or non-Chrome device lab testing. Desktop coverage and rankings are annual. Custom date ranges and sensitivity controls are on the web.
