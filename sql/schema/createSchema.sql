-- Execute in SQL Server using an account authorized to create the database.
IF DB_ID(N'Bono') IS NULL
  CREATE DATABASE Bono;
GO
USE Bono;
GO
IF OBJECT_ID(N'dbo.RawSample', N'U') IS NULL
BEGIN
  CREATE TABLE dbo.RawSample (
    stintPath nvarchar(400) COLLATE Latin1_General_100_BIN2 NOT NULL,
    sampleIndex bigint NOT NULL,
    stintId nvarchar(64) NOT NULL,
    fileName nvarchar(255) NOT NULL,
    payload varbinary(max) NOT NULL,
    CONSTRAINT PK_RawSample PRIMARY KEY (stintPath, sampleIndex),
    CONSTRAINT CK_RawSample_Payload CHECK (DATALENGTH(payload) > 0)
  );
END;
GO
