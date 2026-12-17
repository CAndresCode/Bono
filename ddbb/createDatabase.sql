--======================================================================================================================
-- Author: Camilo Andrés Pérez Cubillos
-- Created: 2026-12-17
-- Purpose: Provisions the complete Bono binary archive database for manual installation.
--======================================================================================================================
-- Execute this entire script in SQL Server Management Studio.
-- Requires SQL Server 2016 SP1 or later for CREATE OR ALTER and large SHA-256 inputs.
-- Back up any existing Bono database before installation.
-- Existing data and legacy relational objects are intentionally preserved.
-- This script is not part of the application runtime.
--======================================================================================================================

--
-- 01. Database
-- Create the database only if it does not already exist.
USE [master];
GO

IF DB_ID(N'Bono') IS NULL
BEGIN
  CREATE DATABASE [Bono];
END;
GO

USE [Bono];
GO

SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
SET ANSI_PADDING ON;
SET ANSI_WARNINGS ON;
SET CONCAT_NULL_YIELDS_NULL ON;
SET ARITHABORT ON;
SET NUMERIC_ROUNDABORT OFF;
SET XACT_ABORT ON;
GO

--
-- 02. Binary archive table
-- Each original BIN is represented by exactly one row, identified by its source path.
-- The payload is stored unchanged, including any padding or exceptional binary values.
IF OBJECT_ID(N'dbo.ING_MV_RawSamples', N'U') IS NULL
BEGIN
  CREATE TABLE [dbo].[ING_MV_RawSamples]
  (
    [id]             BIGINT IDENTITY(1,1) NOT NULL,
    [stintId]        NVARCHAR(64) NOT NULL,
    [sampleIndex]    BIGINT NOT NULL,
    [fileName]       NVARCHAR(255) NOT NULL,
    [sourcePath]     NVARCHAR(400) COLLATE Latin1_General_100_BIN2 NOT NULL,
    [payload]        VARBINARY(MAX) NOT NULL,
    [byteSize]       INT NOT NULL,
    [sourceSha256]   BINARY(32) NOT NULL,
    [createdAt]      DATETIME2(7) NOT NULL
      CONSTRAINT [DF_ING_MV_RawSamples_CreatedAt] DEFAULT SYSUTCDATETIME(),

    CONSTRAINT [PK_ING_MV_RawSamples]
      PRIMARY KEY CLUSTERED ([id]),

    CONSTRAINT [UQ_ING_MV_RawSamples_SourcePath]
      UNIQUE NONCLUSTERED ([sourcePath]),

    CONSTRAINT [CK_ING_MV_RawSamples_ByteSize]
      CHECK ([byteSize] > 0 AND DATALENGTH([payload]) = [byteSize]),

    CONSTRAINT [CK_ING_MV_RawSamples_SourceSha256]
      CHECK (HASHBYTES('SHA2_256', [payload]) = [sourceSha256]),

    CONSTRAINT [CK_ING_MV_RawSamples_SampleIndex]
      CHECK ([sampleIndex] >= 0)
  );
END;
GO

--
-- 03. Table type
-- The column order MUST match domain/models/rawSample.py exactly.
-- SQL Server table types cannot be altered in place.
IF TYPE_ID(N'dbo.TT_ING_MV_RawSamples') IS NULL
BEGIN
  EXEC(N'
    CREATE TYPE [dbo].[TT_ING_MV_RawSamples] AS TABLE
    (
      [stintId]        NVARCHAR(64) NOT NULL,
      [sampleIndex]    BIGINT NOT NULL,
      [fileName]       NVARCHAR(255) NOT NULL,
      [sourcePath]     NVARCHAR(400) COLLATE Latin1_General_100_BIN2 NOT NULL,
      [payload]        VARBINARY(MAX) NOT NULL,
      [byteSize]       INT NOT NULL,
      [sourceSha256]   BINARY(32) NOT NULL,

      PRIMARY KEY ([sourcePath])
    );
  ');
END;
GO

--
-- 04. Contract verification
-- Reject incompatible existing table or TVP columns instead of silently rebuilding them.
DECLARE @expected TABLE
(
  [ordinal] INT NOT NULL,
  [columnName] SYSNAME NOT NULL,
  [typeName] SYSNAME NOT NULL,
  [maxLength] SMALLINT NOT NULL
);

INSERT INTO @expected VALUES
  (1, N'stintId',      N'nvarchar', 128),
  (2, N'sampleIndex',  N'bigint',     8),
  (3, N'fileName',     N'nvarchar', 510),
  (4, N'sourcePath',   N'nvarchar', 800),
  (5, N'payload',      N'varbinary', -1),
  (6, N'byteSize',     N'int',       4),
  (7, N'sourceSha256', N'binary',   32);

DECLARE @typeObjectId INT =
(
  SELECT [type_table_object_id]
  FROM sys.table_types
  WHERE [user_type_id] = TYPE_ID(N'dbo.TT_ING_MV_RawSamples')
);

IF @typeObjectId IS NULL
   OR (SELECT COUNT(*) FROM sys.columns WHERE [object_id] = @typeObjectId) <> 7
   OR EXISTS
   (
     SELECT [ordinal], [columnName], [typeName], [maxLength] FROM @expected
     EXCEPT
     SELECT [column_id], [name], TYPE_NAME([user_type_id]), [max_length]
     FROM sys.columns
     WHERE [object_id] = @typeObjectId AND [is_nullable] = 0
   )
BEGIN
  THROW 50100, 'Existing TVP does not match the Bono contract. Manual migration required.', 1;
END;

IF EXISTS
(
  SELECT [columnName], [typeName], [maxLength] FROM @expected
  EXCEPT
  SELECT [name], TYPE_NAME([user_type_id]), [max_length]
  FROM sys.columns
  WHERE [object_id] = OBJECT_ID(N'dbo.ING_MV_RawSamples') AND [is_nullable] = 0
)
OR COL_LENGTH(N'dbo.ING_MV_RawSamples', N'id') IS NULL
OR COL_LENGTH(N'dbo.ING_MV_RawSamples', N'createdAt') IS NULL
BEGIN
  THROW 50105, 'Existing archive table does not match the Bono contract. Manual migration required.', 1;
END;
GO

--
-- 05. Batch persistence procedure
-- The Python DatabaseService owns the transaction and commits only after validating
-- the returned insertedCount and verifiedCount. This procedure never commits independently.
CREATE OR ALTER PROCEDURE [dbo].[SPB_ING_MV_RawSamples]
  @samples [dbo].[TT_ING_MV_RawSamples] READONLY
AS
BEGIN
  SET NOCOUNT ON;
  SET XACT_ABORT ON;

  --
  -- Reject execution without an active caller-owned transaction.
  IF @@TRANCOUNT = 0
    THROW 50101, 'Transaction required.', 1;

  IF NOT EXISTS (SELECT 1 FROM @samples)
    THROW 50102, 'Empty batch.', 1;

  --
  -- Verify the incoming bytes before writing anything.
  IF EXISTS
  (
    SELECT 1
    FROM @samples
    WHERE [byteSize] <= 0
       OR DATALENGTH([payload]) <> [byteSize]
       OR HASHBYTES('SHA2_256', [payload]) <> [sourceSha256]
  )
    THROW 50103, 'Invalid source size or hash.', 1;

  --
  -- Insert only new paths. Lock the lookup to prevent concurrent duplicate inserts.
  -- Existing paths are never overwritten.
  INSERT INTO [dbo].[ING_MV_RawSamples]
  (
    [stintId], [sampleIndex], [fileName], [sourcePath],
    [payload], [byteSize], [sourceSha256]
  )
  SELECT
    s.[stintId], s.[sampleIndex], s.[fileName], s.[sourcePath],
    s.[payload], s.[byteSize], s.[sourceSha256]
  FROM @samples AS s
  WHERE NOT EXISTS
  (
    SELECT 1
    FROM [dbo].[ING_MV_RawSamples] AS r WITH (UPDLOCK, HOLDLOCK)
    WHERE r.[sourcePath] = s.[sourcePath]
  );

  DECLARE @insertedCount INT = @@ROWCOUNT;

  --
  -- Verify all incoming files, including ones already stored by earlier executions.
  -- Any mismatch aborts the entire batch; the caller rolls back its transaction.
  IF EXISTS
  (
    SELECT 1
    FROM @samples AS s
    LEFT JOIN [dbo].[ING_MV_RawSamples] AS r WITH (UPDLOCK, HOLDLOCK)
      ON r.[sourcePath] = s.[sourcePath]
    WHERE r.[id] IS NULL
       OR r.[stintId] <> s.[stintId]
       OR r.[sampleIndex] <> s.[sampleIndex]
       OR r.[fileName] <> s.[fileName]
       OR r.[byteSize] <> s.[byteSize]
       OR DATALENGTH(r.[payload]) <> s.[byteSize]
       OR r.[payload] <> s.[payload]
       OR r.[sourceSha256] <> s.[sourceSha256]
       OR HASHBYTES('SHA2_256', r.[payload]) <> s.[sourceSha256]
  )
    THROW 50104, 'Stored file differs from source; transaction rejected.', 1;

  --
  -- Return the exact two-column result expected by PersistRawResult.FromRows.
  SELECT @insertedCount AS [insertedCount], COUNT(*) AS [verifiedCount]
  FROM @samples;
END;
GO

--
-- 06. Installation verification
-- Read-only inventory of the three required database objects.
SELECT DB_NAME() AS [databaseName],
       OBJECT_ID(N'dbo.ING_MV_RawSamples', N'U') AS [archiveTableId],
       TYPE_ID(N'dbo.TT_ING_MV_RawSamples') AS [tableTypeId],
       OBJECT_ID(N'dbo.SPB_ING_MV_RawSamples', N'P') AS [procedureId];
GO
