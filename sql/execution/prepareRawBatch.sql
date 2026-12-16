SET NOCOUNT ON;
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;
IF OBJECT_ID('tempdb..#RawBatch') IS NOT NULL
  DROP TABLE #RawBatch;

CREATE TABLE #RawBatch (
  stintPath nvarchar(400) COLLATE Latin1_General_100_BIN2 NOT NULL,
  sampleIndex bigint NOT NULL,
  stintId nvarchar(64) NOT NULL,
  fileName nvarchar(255) NOT NULL,
  payload varbinary(max) NOT NULL,
  PRIMARY KEY (stintPath, sampleIndex)
);
