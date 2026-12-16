-- Execute against the target database configured in app.config.json.
CREATE OR ALTER FUNCTION dbo.SourceCode(@raw VARBINARY(64))
RETURNS VARBINARY(64)
AS
BEGIN
  DECLARE @i INT = 1;
  WHILE @i <= DATALENGTH(@raw) AND SUBSTRING(@raw, @i, 1) <> 0x00
    SET @i += 1;
  RETURN SUBSTRING(@raw, 1, @i - 1);
END;
GO
