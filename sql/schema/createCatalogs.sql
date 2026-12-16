-- Execute against the target database configured in app.config.json.
SET XACT_ABORT ON;
BEGIN TRANSACTION;

CREATE TABLE dbo.CarClass (
  id INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_CarClass PRIMARY KEY,
  sourceCode VARBINARY(64) NOT NULL CONSTRAINT UQ_CarClass_sourceCode UNIQUE,
  displayName NVARCHAR(128) NULL,
  CONSTRAINT CK_CarClass_sourceCode CHECK (DATALENGTH(sourceCode) > 0)
);

CREATE TABLE dbo.Car (
  id INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Car PRIMARY KEY,
  carClassId INT NOT NULL,
  sourceCode VARBINARY(64) NOT NULL,
  displayName NVARCHAR(128) NULL,
  CONSTRAINT FK_Car_CarClass FOREIGN KEY (carClassId) REFERENCES dbo.CarClass(id),
  CONSTRAINT UQ_Car_sourceCode UNIQUE (carClassId, sourceCode),
  CONSTRAINT CK_Car_sourceCode CHECK (DATALENGTH(sourceCode) > 0)
);

CREATE TABLE dbo.Track (
  id INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Track PRIMARY KEY,
  sourceCode VARBINARY(64) NOT NULL CONSTRAINT UQ_Track_sourceCode UNIQUE,
  displayName NVARCHAR(128) NULL,
  CONSTRAINT CK_Track_sourceCode CHECK (DATALENGTH(sourceCode) > 0)
);

CREATE TABLE dbo.TrackLayout (
  id INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_TrackLayout PRIMARY KEY,
  trackId INT NOT NULL,
  sourceCode VARBINARY(64) NOT NULL,
  displayName NVARCHAR(128) NULL,
  CONSTRAINT FK_TrackLayout_Track FOREIGN KEY (trackId) REFERENCES dbo.Track(id),
  CONSTRAINT UQ_TrackLayout_sourceCode UNIQUE (trackId, sourceCode)
);

-- Stint metadata is assigned only after verifying the source is homogeneous.
ALTER TABLE dbo.Stint ADD carId INT NULL, trackLayoutId INT NULL;
ALTER TABLE dbo.Stint ADD CONSTRAINT FK_Stint_Car FOREIGN KEY (carId) REFERENCES dbo.Car(id);
ALTER TABLE dbo.Stint ADD CONSTRAINT FK_Stint_TrackLayout FOREIGN KEY (trackLayoutId) REFERENCES dbo.TrackLayout(id);

-- Preserve original participant bytes; catalog resolution is optional for empty slots.
ALTER TABLE dbo.RawParticipant ADD carId INT NULL;
ALTER TABLE dbo.RawParticipant ADD CONSTRAINT FK_RawParticipant_Car FOREIGN KEY (carId) REFERENCES dbo.Car(id);

COMMIT TRANSACTION;
GO
