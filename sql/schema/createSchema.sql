-- Run in the configured target database. Preserve any existing relational archive.
SET XACT_ABORT ON;
BEGIN TRY
  BEGIN TRANSACTION;
  IF OBJECT_ID(N'dbo.RawSample', N'U') IS NOT NULL
     AND COL_LENGTH(N'dbo.RawSample', N'payload') IS NULL
  BEGIN
    IF OBJECT_ID(N'dbo.RawSampleRelationalLegacy', N'U') IS NOT NULL
      THROW 50100, 'Legacy archive already exists; resolve manually.', 1;
    EXEC sys.sp_rename N'dbo.RawSample', N'RawSampleRelationalLegacy';
  END;

  IF OBJECT_ID(N'dbo.RawSample', N'U') IS NULL
  BEGIN
    CREATE TABLE dbo.RawSample (
      id BIGINT IDENTITY(1,1) NOT NULL PRIMARY KEY,
      stintId NVARCHAR(64) NOT NULL,
      sampleIndex BIGINT NOT NULL,
      fileName NVARCHAR(255) NOT NULL,
      sourcePath NVARCHAR(400) COLLATE Latin1_General_100_BIN2 NOT NULL,
      payload VARBINARY(MAX) NOT NULL,
      byteSize INT NOT NULL,
      sourceSha256 BINARY(32) NOT NULL,
      createdAt DATETIME2(7) NOT NULL DEFAULT SYSUTCDATETIME(),
      CONSTRAINT UQ_RawBinary_sourcePath UNIQUE (sourcePath),
      CONSTRAINT CK_RawBinary_size CHECK (byteSize > 0 AND DATALENGTH(payload) = byteSize),
      CONSTRAINT CK_RawBinary_hash CHECK (HASHBYTES('SHA2_256', payload) = sourceSha256),
      CONSTRAINT CK_RawBinary_index CHECK (sampleIndex >= 0)
    );
  END;
  COMMIT TRANSACTION;
END TRY
BEGIN CATCH
  IF XACT_STATE() <> 0 ROLLBACK TRANSACTION;
  THROW;
END CATCH;
GO
