# Bono

Python 3.12.10 / Windows / SQL Server / pyodbc.

IngestionPipeline discovers stints, decodes all Shared Memory V14 fields and sends relational TVPs to dbo.PersistRaw. The SQL procedure resolves catalog IDs, inserts missing records and compares every persisted row against its source collection before the batch commits. No BIN is deleted. Run only when Nexus is stopped.

## Deploy
Create or select the database named by database.database in app.config.json using your SQL Server administration tool. All deployment scripts execute in the current database context and no longer create or select a fixed database. Verify the selected database before running them. For a new database, deploy sql/schema/createSchema.sql, then sql/schema/createCatalogs.sql, then sql/types/rawSampleV14Collection.sql, rawWheelCollection.sql, rawParticipantCollection.sql, rawValueExceptionCollection.sql, then sql/procedures/sourceCode.sql and persistRaw.sql. Do not use the old binary payload schema. Configure database authentication (windows), the SQL instance and database.scriptsPath (relative to app.config.json or absolute), and install requirements.txt and Microsoft ODBC Driver 18.

IEEE 754 binary32 constants are owned by Ieee754Binary32; the sample exception slot is owned by RawValueException. The decoder uses audited explicit little-endian offsets rather than ctypes to avoid native padding dependencies. sql/fieldMapping.csv documents the field mapping. Special float representations and noncanonical bool bytes are preserved in RawValueException. Padding bytes are not stored.

Verification is transactional per batch; no whole-stint deletion clearance is implemented. SQL Server/ODBC integration tests remain required, including empty exception TVPs and binary payload transmission. Keep original BINs until full source-to-database verification and backup restore tests are completed.

Tests: python -m unittest discover -s tests -v

## Logging
Bono writes dated daily logs to C:/Data/Logs/Bono_YYYY-MM-DD.log by default, using the Nexus daily file handler and logging lifecycle. Configure the location, banners, levels and diagnostic templates in app.config.json. Startup, shutdown, step timing, real decoding batches and persistence batches are logged; exceptions retain tracebacks. If JSON cannot be read or logging initialization fails, the bootstrap exception is reported to stderr.
