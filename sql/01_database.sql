IF DB_ID('COVIDAtlas') IS NULL EXEC('CREATE DATABASE COVIDAtlas');
GO
USE COVIDAtlas;
GO
IF SCHEMA_ID('atlas') IS NULL EXEC('CREATE SCHEMA atlas');
GO
IF OBJECT_ID('atlas.Runs') IS NULL
BEGIN
 CREATE TABLE atlas.Runs(runId uniqueidentifier PRIMARY KEY, loaded datetime2 DEFAULT SYSUTCDATETIME(), rawRows int, cleanRows int, rejected int, checksumHex varchar(64));
 CREATE TABLE atlas.DimCountry(code char(3) PRIMARY KEY,country nvarchar(100) UNIQUE,continent nvarchar(40),[numeric] int,population bigint CHECK(population>0));
 CREATE TABLE atlas.DimWeek([week] date PRIMARY KEY, known int,pairedBoundary int);
 CREATE TABLE atlas.FactCountryWeek(code char(3) REFERENCES atlas.DimCountry,[week] date REFERENCES atlas.DimWeek,cases bigint,deaths bigint,revisions int,vaccinated bigint,vaccinatedAge int,hospital bigint,hospitalAge int,paired int CHECK(paired IN (0,1)),runId uniqueidentifier REFERENCES atlas.Runs,PRIMARY KEY(code,[week]));
 CREATE INDEX ix_week ON atlas.FactCountryWeek([week],code) INCLUDE(cases,deaths,paired);
END;
GO
CREATE OR ALTER VIEW atlas.Weekly AS
 SELECT f.code,f.[week],cases,deaths,revisions,vaccinated,vaccinatedAge,hospital,hospitalAge,known,paired,pairedBoundary AS insideYear
 FROM atlas.FactCountryWeek f JOIN atlas.DimWeek d ON d.[week]=f.[week];
GO
CREATE OR ALTER VIEW atlas.Annual AS
 SELECT w.code,c.country,c.continent,c.population,YEAR(w.[week]) yr,SUM(cases) cases,SUM(deaths) deaths,
 SUM(deaths)*1000000.0/NULLIF(c.population,0) rate,AVG(1.0*paired) coverage,MIN(known) known
 FROM atlas.Weekly w JOIN atlas.DimCountry c ON w.code=c.code
 WHERE insideYear=1 GROUP BY w.code,c.country,c.continent,c.population,YEAR(w.[week]);
GO
CREATE OR ALTER VIEW atlas.Ranked AS
 SELECT *,DENSE_RANK() OVER(PARTITION BY yr ORDER BY deaths DESC) totalRank,
 DENSE_RANK() OVER(PARTITION BY yr ORDER BY rate DESC) rateRank
 FROM atlas.Annual WHERE known=1 AND coverage>=0.9 AND cases>0 AND population>0;
GO
