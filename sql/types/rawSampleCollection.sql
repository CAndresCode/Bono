-- Run in Bono before deploying dbo.PersistRaw.
IF TYPE_ID(N'dbo.RawSampleCollection') IS NULL
BEGIN
  CREATE TYPE dbo.RawSampleCollection AS TABLE (
    stintPath nvarchar(400) COLLATE Latin1_General_100_BIN2 NOT NULL,
    sampleIndex bigint NOT NULL,
    stintId nvarchar(64) NOT NULL,
    fileName nvarchar(255) NOT NULL,
    payload varbinary(max) NOT NULL,
    PRIMARY KEY (stintPath, sampleIndex)
  );
END;
GO
