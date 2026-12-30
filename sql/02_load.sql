-- Run through load_sql.py. Bind dimension JSON, fact JSON, audit counts and digest.
SET NOCOUNT ON;
SET XACT_ABORT ON;
BEGIN TRY
 BEGIN TRAN;
 DECLARE @id uniqueidentifier=NEWID(), @countries nvarchar(max)=?, @facts nvarchar(max)=?;
 SELECT * INTO #staging FROM OPENJSON(@facts) WITH(code char(3),[week] date,cases bigint,deaths bigint,revisions int,vaccinated bigint,vaccinatedAge int,hospital bigint,hospitalAge int,known int,paired int,insideYear int);
 IF EXISTS(SELECT 1 FROM #staging GROUP BY code,[week] HAVING COUNT(*)>1) THROW 51000,'Duplicate country week',1;
 IF NOT EXISTS(SELECT 1 FROM #staging) THROW 51001,'Empty load',1;
 INSERT atlas.Runs(runId,rawRows,cleanRows,rejected,checksumHex) VALUES(@id,?,?,?,?);
 DELETE FROM atlas.FactCountryWeek;
 DELETE FROM atlas.DimWeek;
 DELETE FROM atlas.DimCountry;
 INSERT atlas.DimCountry SELECT * FROM OPENJSON(@countries) WITH(code char(3),country nvarchar(100),continent nvarchar(40),[numeric] int,population bigint);
 INSERT atlas.DimWeek SELECT DISTINCT [week],known,insideYear FROM #staging;
 INSERT atlas.FactCountryWeek SELECT code,[week],cases,deaths,revisions,vaccinated,vaccinatedAge,hospital,hospitalAge,paired,@id FROM #staging;
 DROP TABLE #staging;
 COMMIT;
END TRY
BEGIN CATCH
 IF @@TRANCOUNT>0 ROLLBACK;
 THROW;
END CATCH;
