-- Execute against the target database configured in app.config.json.
IF TYPE_ID(N'dbo.RawValueExceptionCollection') IS NULL
  CREATE TYPE dbo.RawValueExceptionCollection AS TABLE (
    [sampleIndex] BIGINT NOT NULL,
    [scope] TINYINT NOT NULL,
    [slotIndex] TINYINT NOT NULL,
    [fieldName] VARCHAR(64) COLLATE Latin1_General_100_BIN2 NOT NULL,
    [rawBits] VARBINARY(4) NOT NULL,
    PRIMARY KEY ([sampleIndex], [scope], [slotIndex], [fieldName])
  );
GO
