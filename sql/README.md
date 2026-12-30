# SQL Server walkthrough

Use ODBC Driver 18, Windows integrated authentication and SQL Server 2019 or later. Run python/main.py sql from the root. Default local server is .\SQLEXPRESS. ATLAS_SERVER overrides it for trusted local instances. The trusted certificate option is for the local developer machine.

1. 01_database.sql creates COVIDAtlas if absent. The Python driver refuses to reuse a database without the atlas.Runs marker. Use SSMS only on the dedicated database.
2. 02_load.sql is a parameterized batch for pyodbc. JSON parameters contain Country and Weekly, followed by raw, clean, rejected and checksum. A temporary staging table checks duplicates. XACT_ABORT and TRY/CATCH protect the last committed snapshot. The run log survives refresh. FactCountryWeek has one key per country and Sunday and a date index. DimWeek.pairedBoundary means the entire week belongs to one year. Snapshots are already reduced to the same grain.
3. In SSMS select COVIDAtlas and execute 03_analysis.sql. The driver saves the first five rows per batch under results. Annual counts assume complete weeks within each calendar year. The partial 2026 horizon has uncertain cadence.

## Reading the extracts

|Query|Observed result and interpretation|
|---|---|
|[01](results/01.csv)|643,812 rows accepted and zero rejected. All source rows reconcile before analytical exclusions.|
|[02](results/02.csv)|Afghanistan had 51 populated case weeks in 2020 and zero fresh hospital weeks. Reporting varies by indicator.|
|[03](results/03.csv)|186 eligible countries recorded 3,455,080 deaths in the 2021 window. Annual cohorts vary.|
|[04](results/04.csv)|The US led counts at 450,017, equivalent to 1,317.6 per million.|
|[05](results/05.csv)|San Marino moved from 172 to 44. Its small denominator matters.|
|[06](results/06.csv)|India reported 1,564 deaths in the week ending 10 January, below the trailing mean of 1,995. The window includes December.|
|[07](results/07.csv)|The 10 January report was 13.73% below the previous week. An absent or zero base would yield NULL.|
|[08](results/08.csv)|India's highest weekly report was 28,982 on 23 May 2021. This is a reporting date.|
|[09](results/09.csv)|Twelve eligible South American countries together recorded 1,780.8 deaths per million. Large countries receive proportional weight.|
|[10](results/10.csv)|China recorded 32,388 more deaths across 51 matched week positions in 2022. Reporting practices may differ.|
|[11](results/11.csv)|The UAE value of 88.45% was two days old at cutoff.|
|[12](results/12.csv)|The three peers share 50 complete weeks. India's matched count is 328,167, below its independent 51-week sum.|
|[13](results/13.csv)|Zero negative input days appeared in 2021. OWID can suppress corrections upstream. Affected-week net includes all days of flagged weeks.|
|[14](results/14.csv)|Australia supplied 51 fresh weeks averaging 431.9 patients. This describes occupancy.|
|[15](results/15.csv)|A million-person floor reduced the largest upward shift from 128 to 70 places.|
