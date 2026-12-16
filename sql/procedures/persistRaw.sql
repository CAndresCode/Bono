-- Run in the Bono database after creating the schema.
CREATE OR ALTER PROCEDURE dbo.PersistRaw
  @samples dbo.RawSampleCollection READONLY
AS
BEGIN
  SET NOCOUNT ON;
  SET XACT_ABORT ON;

  IF EXISTS (
    SELECT 1 FROM @samples b
    JOIN dbo.RawSample r WITH (UPDLOCK, HOLDLOCK)
      ON r.stintPath = b.stintPath AND r.sampleIndex = b.sampleIndex
    WHERE DATALENGTH(r.payload) <> DATALENGTH(b.payload)
       OR r.payload <> b.payload OR r.fileName <> b.fileName OR r.stintId <> b.stintId
  )
    THROW 50001, 'Source identity already exists with different data.', 1;

  INSERT dbo.RawSample (stintPath, sampleIndex, stintId, fileName, payload)
  SELECT b.stintPath, b.sampleIndex, b.stintId, b.fileName, b.payload
  FROM @samples b
  WHERE NOT EXISTS (
    SELECT 1 FROM dbo.RawSample r WITH (UPDLOCK, HOLDLOCK)
    WHERE r.stintPath = b.stintPath AND r.sampleIndex = b.sampleIndex
  );

  SELECT @@ROWCOUNT AS insertedCount;
END;
GO
