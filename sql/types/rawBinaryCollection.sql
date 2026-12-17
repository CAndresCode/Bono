-- Run in the configured target database.
IF TYPE_ID(N'dbo.RawBinaryCollection') IS NULL
  EXEC(N'CREATE TYPE dbo.RawBinaryCollection AS TABLE (
    stintId NVARCHAR(64) NOT NULL,
    sampleIndex BIGINT NOT NULL,
    fileName NVARCHAR(255) NOT NULL,
    sourcePath NVARCHAR(400) COLLATE Latin1_General_100_BIN2 NOT NULL PRIMARY KEY,
    payload VARBINARY(MAX) NOT NULL,
    byteSize INT NOT NULL,
    sourceSha256 BINARY(32) NOT NULL
  )');
GO
