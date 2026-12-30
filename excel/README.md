# Workbook refresh

The Python build writes COVID_Data_Audit.xlsx, eight sheets and sample.csv. The current sample has 348 rows from six countries. Read_Me gives the rules. Raw_Sample retains ISO text. Clean_Sample uses explicit DATE extraction, TRIM, CLEAN, INDEX/MATCH, ISNUMBER, IFERROR and COUNTIFS. Formula cells recalculate in Excel. Reconciliation compares six 2021 sample totals against Python. These are sample checks, distinct from the full period checks in docs. Coverage divides populated fields by existing source rows. The workbook was reopened programmatically. Microsoft Excel recalculated all six reconciliation rows with a zero difference.

For an optional refresh connection, use Data → Get Data → From Other Sources → Blank Query. Paste Import.pq into Advanced Editor and name it ImportSample. Create a Text parameter named SamplePath with the full location of excel/sample.csv. A new blank query with = ImportSample(SamplePath) can load to a new worksheet. Use Refresh All when the sample changes. The pipeline itself requires no manual edits.

Pivot_Summary is a formula summary. To make a native PivotTable select the complete Clean_Sample range, Insert → PivotTable → New Worksheet. Add Country to Rows, Year to Columns and Deaths to Values. Choose Sum under Value Field Settings and filter Status to Observed. Leave empty cells blank.
