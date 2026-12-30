# Atlas Desktop

Open Atlas.pbip in Power BI Desktop and choose Home → Refresh. The default Snapshot mode expands compressed curated Country and Weekly CSVs locally. No account or SQL service is needed. Desktop may report empty tables before the first refresh. Select one year. A cleared or multiple selection defaults to 2021.

Under Transform data → Edit parameters, switch SourceMode to Files and set FolderPath to the absolute data/processed directory to read regenerated files. For SQL set SourceMode to SQL, ServerName to your trusted local SQL instance and DatabaseName to COVIDAtlas. Use Windows authentication and a trusted server certificate. Desktop's direct SQL connector was blocked by its encryption requirement on the test machine. Only Snapshot mode was refreshed in Desktop. The standalone SQL Server pipeline ran through ODBC.

```mermaid
erDiagram
 Country ||--o{ Weekly : code
 Calendar ||--o{ Weekly : week
```

Weekly stores a Sunday row for every country even when measures are blank. Calendar lists full within-year weeks. Period, Highlight and Peers are disconnected selection tables. Excluded inventories the remaining entities. Single-direction dimension filters prevent double counting. A highlighted country cannot shrink the ranking universe. Region filters change both rankings. Peer selection defaults to USA and Brazil. At most the first three selected countries alphabetically are used plus India. The rank page shows excluded countries with empty ranks. Dates and ages remain visible when stale stocks are hidden.

## Desktop checklist

- Refresh Snapshot, clear slicers, confirm 186 countries, 195,120,342 cases and 3,455,080 deaths.
- In DAX query view run Validate.dax. Compare the three rows with docs/reconciliation.csv. Require exact counts and ranks, and within 0.005 per million for displayed values.
- Check that India has no hospital observation and 328,167 deaths over the 50 matched weeks with Brazil and the US.
- Select 2022 for 191 countries and 2024 for zero eligible rankings. Inspect the coverage page for missing periods. Right-click a numeric cell in a country row → Drill through → Country detail. Ctrl-click Reset in editing mode.
- Test filters, highlights, map settings and drill-through on the target machine. The map requires Desktop mapping support. Measure definitions live in Measures.dax and model.bim.

To refresh an embedded snapshot rerun python/powerbi.py after generating the CSVs. This regenerates report definitions, so keep custom Desktop edits in a separate copy. Local caches are excluded. No PBIX or hosted model is included.
