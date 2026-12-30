# Kartik Gore | Portfolio materials

B.Tech in Artificial Intelligence and Data Science

## Résumé

- Built a reproducible Python and SQL Server workflow for 643,812 OWID records, with an Excel audit, 70,952 country-week records and 15 analytical queries.
- Developed a five-page Power BI report and seven-route Next.js atlas comparing 186 countries in 2021. Reconciled three country results across Python, SQL Server, Power BI and public data exports.

## 60-second demo

**0–12 seconds**

Open Overview. “India ranked third by reported deaths in this 2021 window. Does that mean it ranked third relative to population?”

**12–25 seconds**

Open Rank Explorer. “Using one fixed population series, India moves to 109th. Both ranks use the same 186 countries, so changing the denominator explains the difference.”

**25–38 seconds**

Set the population floor to one million. “San Marino led the upward moves with no minimum. Now Trinidad and Tobago leads. Small denominators can change the headline.”

**38–49 seconds**

Open India. “Brazil, India and the United States share 50 complete weeks. That explains why India's peer total differs from its individual result.”

**49–60 seconds**

Visit Data Quality and Project. “I checked high-level findings against SQL and Power BI. The workbook lets you trace a sample back to individual reports. The rankings describe reporting, not personal risk.”

## LinkedIn draft

What happens when you divide reported COVID-19 deaths by population? In the complete weeks of 2021, India moved from third in total deaths to 109th per million among 186 eligible countries. I built COVID-19 Atlas to explore that difference and show how the answer changes with population and coverage filters. I used Excel, Python, SQL Server, Power BI and Next.js. The hardest part was deciding when missing observations make comparisons unreliable. My next question is how age standardization would change the rankings.

## Interview questions

1. **Why 2021?** It predates the weekly reporting transition and includes 186 countries at the default completeness rule.
2. **Why 51 weeks?** The year begins and ends midweek. Only 4 January through 26 December fits complete Monday–Sunday intervals.
3. **Why 2022 population?** OWID's compact transformation fixes that reference. Keeping it constant isolates count changes but introduces a mismatch with actual historical populations.
4. **How did you prevent double counting?** Aggregate and territorial series are classified before aggregation. The fact table key is country and Sunday. Snapshots use the last valid record.
5. **Why dense rank?** Equal values share a position without a skipped subsequent rank. Alphabetical ordering breaks display ties only.
6. **Why is India's matched count different?** The peer chart uses the same 50 paired weeks for Brazil, India and the USA. India's individual window has 51.
7. **Can a zero be missing?** A recorded zero is retained. Some zeros may reflect reporting conventions. A null is never converted to zero.
8. **Why no vaccine effectiveness claim?** Coverage snapshots cannot control for age, prior infection, time since doses or exposure.
9. **How would you debug a failed refresh?** Compare manifest and field definitions, review row-level errors, confirm fact uniqueness, then rerun the three reconciliation slices before publishing.
10. **What did the threshold test show?** At a million-person minimum the cohort fell to 154 and the strongest rise was 70 positions. Full completeness reduced those figures to 150 and 68.
