# COVID-19 Atlas | Kartik Gore

**Question**

Which countries move most when reported deaths are adjusted for population?

A ranking of counts answers a workload question. A rate allows comparisons across differently sized countries. Neither measure identifies policy effects or individual risk.

**Approach**

I profiled 643,812 OWID rows and kept source totals and territories separate from country observations. I aggregated incident reports over 51 complete Monday–Sunday weeks from 4 January through 26 December 2021. Of 196 country series, 186 passed the reporting and denominator checks. I calculated descending dense ranks over exactly that set.

**Evidence**

San Marino reported 36 deaths. With 34,113 residents in the fixed 2022 population series, that corresponds to 1,055.3 per million. It rose from 172nd to 44th. India recorded 330,247 deaths and moved from 3rd to 109th. Pakistan fell 107 places, the largest decline.

**Sensitivity**

Restricting the cohort to populations of at least one million reduced the sample to 154. Trinidad and Tobago led the upward shifts at 70 places. Requiring 100% paired completeness reduced that sample to 150 and its shift to 68.

**Recommendation**

Show count, rate, population and reporting coverage together. Let readers change thresholds. A single small-population event can move a rate substantially. Treat recorded zeros with caution, especially after daily reporting requirements changed.

**Verification**

Python, SQL Server and the web export agree for the 2021 eligible set. See the repository reconciliation sheet for Power BI status.

Adapted from WHO and Our World in Data, CC BY 4.0. Source and definitions at https://docs.owid.io/projects/etl/api/covid/
