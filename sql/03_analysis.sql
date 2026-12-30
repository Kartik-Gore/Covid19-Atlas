-- 01 How many source rows were rejected?
SELECT TOP 1 rawRows,cleanRows,rejected,rawRows-cleanRows-rejected AS discrepancy FROM atlas.Runs ORDER BY loaded DESC;
GO
-- 02 Which country-years have gaps in cases or deaths?
SELECT code,YEAR([week]) yr,COUNT(*) expected,COUNT(cases) caseWeeks,COUNT(deaths) deathWeeks,SUM(CASE WHEN hospitalAge<=6 THEN 1 ELSE 0 END) hospitalWeeks,SUM(CASE WHEN vaccinatedAge<=6 THEN 1 ELSE 0 END) vaccineWeeks FROM atlas.Weekly WHERE insideYear=1 GROUP BY code,YEAR([week]) ORDER BY yr,code;
GO
-- 03 What are the eligible annual totals?
SELECT yr,COUNT(*) countries,SUM(cases) cases,SUM(deaths) deaths FROM atlas.Ranked GROUP BY yr ORDER BY yr;
GO
-- 04 Which countries reported the most deaths in 2021?
SELECT country,deaths,rate FROM atlas.Ranked WHERE yr=2021 ORDER BY deaths DESC,country;
GO
-- 05 Who moves closest to rank one after normalization?
WITH shifts AS (SELECT country,totalRank,rateRank,totalRank-rateRank shift FROM atlas.Ranked WHERE yr=2021)
SELECT * FROM shifts ORDER BY shift DESC,country;
GO
-- 06 What is India's trailing average on the complete week spine?
WITH trend AS (SELECT [week],deaths,COUNT(deaths) OVER(ORDER BY [week] ROWS BETWEEN 3 PRECEDING AND CURRENT ROW) n,AVG(1.0*deaths) OVER(ORDER BY [week] ROWS BETWEEN 3 PRECEDING AND CURRENT ROW) mean4 FROM atlas.Weekly WHERE code='IND')
SELECT [week],deaths,CASE WHEN n=4 THEN mean4 END avg4 FROM trend WHERE [week] BETWEEN '20210110' AND '20211226' ORDER BY [week];
GO
-- 07 How did deaths change from the preceding week?
WITH a AS (SELECT [week],deaths,LAG(deaths) OVER(ORDER BY [week]) priorDeaths FROM atlas.Weekly WHERE code='IND')
SELECT *,100.0*(deaths-priorDeaths)/NULLIF(priorDeaths,0) pctChange FROM a WHERE [week] BETWEEN '20210110' AND '20211226' ORDER BY [week];
GO
-- 08 Which week peaked first in a tie?
WITH p AS (SELECT w.code,w.[week],w.deaths,ROW_NUMBER() OVER(PARTITION BY w.code ORDER BY w.deaths DESC,w.[week]) pos FROM atlas.Weekly w JOIN atlas.Ranked r ON r.code=w.code AND r.yr=2021 WHERE w.[week] BETWEEN '20210110' AND '20211226')
SELECT * FROM p WHERE pos=1 ORDER BY deaths DESC,code;
GO
-- 09 What is the regional rate using aligned population sums?
SELECT continent,COUNT(*) countries,SUM(deaths)*1000000.0/NULLIF(SUM(population),0) rate FROM atlas.Ranked WHERE yr=2021 GROUP BY continent ORDER BY rate DESC;
GO
-- 10 How did reported deaths change for matched weeks in two eligible years?
WITH p AS (SELECT w.code,YEAR([week]) yr,ROW_NUMBER() OVER(PARTITION BY w.code,YEAR([week]) ORDER BY [week]) i,w.deaths FROM atlas.Weekly w JOIN atlas.Ranked r ON w.code=r.code AND YEAR(w.[week])=r.yr WHERE insideYear=1)
SELECT a.code,COUNT(*) commonWeeks,SUM(a.deaths) y2021,SUM(b.deaths) y2022,SUM(b.deaths-a.deaths) change FROM p a JOIN p b ON a.code=b.code AND a.i=b.i WHERE a.yr=2021 AND b.yr=2022 AND a.deaths IS NOT NULL AND b.deaths IS NOT NULL GROUP BY a.code ORDER BY change DESC,a.code;
GO
-- 11 Who had fresh original-protocol coverage at the cutoff?
SELECT c.country,w.vaccinatedAge,DATEADD(day,-vaccinatedAge,[week]) observed,CASE WHEN vaccinatedAge<=28 THEN 100.0*vaccinated/NULLIF(c.population,0) END pct FROM atlas.Weekly w JOIN atlas.DimCountry c ON w.code=c.code WHERE [week]='20211226' ORDER BY pct DESC,country;
GO
-- 12 How does India compare on the exact same reported weeks?
WITH a AS (SELECT *,COUNT(*) OVER(PARTITION BY [week]) n FROM atlas.Weekly WHERE code IN ('IND','USA','BRA') AND paired=1 AND [week] BETWEEN '20210110' AND '20211226')
SELECT a.code,COUNT(*) commonWeeks,SUM(deaths) deaths,SUM(deaths)*1000000.0/MAX(population) rate FROM a JOIN atlas.DimCountry c ON a.code=c.code WHERE n=3 GROUP BY a.code ORDER BY rate DESC;
GO
-- 13 How much do weeks containing negative inputs contribute to reported deaths?
SELECT YEAR([week]) yr,SUM(revisions) flaggedDays,SUM(CASE WHEN revisions>0 THEN deaths ELSE 0 END) affectedWeekNet FROM atlas.Weekly GROUP BY YEAR([week]) ORDER BY yr;
GO
-- 14 How often is a within-week hospital snapshot available?
SELECT code,COUNT(*) freshWeeks,AVG(1.0*hospital) meanOfSnapshots FROM atlas.Weekly WHERE hospitalAge<=6 AND [week] BETWEEN '20210110' AND '20211226' GROUP BY code ORDER BY freshWeeks DESC,code;
GO
-- 15 How sensitive is the largest upward shift to cohort rules?
WITH r AS (SELECT country,minPop,threshold,DENSE_RANK() OVER(PARTITION BY minPop,threshold ORDER BY deaths DESC)-DENSE_RANK() OVER(PARTITION BY minPop,threshold ORDER BY rate DESC) shift,COUNT(*) OVER(PARTITION BY minPop,threshold) n FROM atlas.Annual CROSS JOIN (VALUES(0),(1000000)) p(minPop) CROSS JOIN (VALUES(0.90),(1.00)) q(threshold) WHERE yr=2021 AND cases>0 AND known=1 AND population>0 AND population>=minPop AND coverage>=threshold),
p AS (SELECT *,ROW_NUMBER() OVER(PARTITION BY minPop,threshold ORDER BY shift DESC,country) i FROM r)
SELECT * FROM p WHERE i=1 ORDER BY minPop,threshold;
