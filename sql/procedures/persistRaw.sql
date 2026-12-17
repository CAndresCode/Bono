-- Run in the configured target database.
CREATE OR ALTER PROCEDURE dbo.PersistRaw
  @samples dbo.RawBinaryCollection READONLY
AS
BEGIN
  SET NOCOUNT ON;
  SET XACT_ABORT ON;

  IF @@TRANCOUNT = 0 THROW 50101, 'Transaction required.', 1;
  IF NOT EXISTS (SELECT 1 FROM @samples) THROW 50102, 'Empty batch.', 1;
  IF EXISTS (
    SELECT 1 FROM @samples
    WHERE byteSize <= 0 OR DATALENGTH(payload) <> byteSize
      OR HASHBYTES('SHA2_256', payload) <> sourceSha256
  ) THROW 50103, 'Invalid source size or hash.', 1;

  INSERT dbo.RawSample (stintId, sampleIndex, fileName, sourcePath, payload, byteSize, sourceSha256)
  SELECT s.stintId, s.sampleIndex, s.fileName, s.sourcePath, s.payload, s.byteSize, s.sourceSha256
  FROM @samples s
  WHERE NOT EXISTS (
    SELECT 1 FROM dbo.RawSample r WITH (UPDLOCK, HOLDLOCK)
    WHERE r.sourcePath = s.sourcePath
  );

  DECLARE @insertedCount INT = @@ROWCOUNT;

  IF EXISTS (
    SELECT 1 FROM @samples s
    LEFT JOIN dbo.RawSample r WITH (UPDLOCK, HOLDLOCK) ON r.sourcePath = s.sourcePath
    WHERE r.id IS NULL OR r.stintId <> s.stintId OR r.sampleIndex <> s.sampleIndex
      OR r.fileName <> s.fileName OR r.byteSize <> s.byteSize
      OR DATALENGTH(r.payload) <> s.byteSize OR r.payload <> s.payload
      OR r.sourceSha256 <> s.sourceSha256 OR HASHBYTES('SHA2_256', r.payload) <> s.sourceSha256
  ) THROW 50104, 'Stored file differs from source; transaction rejected.', 1;

  SELECT @insertedCount AS insertedCount, COUNT(*) AS verifiedCount FROM @samples;
END;
GO
