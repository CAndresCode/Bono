# Bono

Python 3.12.10 / Windows / SQL Server / pyodbc.

IngestionPipeline discovers stints, decodes all Shared Memory V14 fields and sends relational TVPs to dbo.PersistRaw. The SQL procedure resolves catalog IDs, inserts missing records and compares every persisted row against its source collection before the batch commits. No BIN is deleted. Run only when Nexus is stopped.

## Deploy
Use the previously delivered relational tables and catalog scripts on a Bono database. Do not use the old binary payload schema. Deploy sql/types/rawSampleV14Collection.sql, rawWheelCollection.sql, rawParticipantCollection.sql, rawValueExceptionCollection.sql, then sql/procedures/sourceCode.sql and persistRaw.sql. Configure database authentication (windows), the SQL instance and database.scriptsPath (relative to app.config.json or absolute), and install requirements.txt and Microsoft ODBC Driver 18.

The decoder uses audited explicit little-endian offsets rather than ctypes to avoid native padding dependencies. sql/fieldMapping.csv documents the field mapping. Special float representations and noncanonical bool bytes are preserved in RawValueException. Padding bytes are not stored.

Verification is transactional per batch; no whole-stint deletion clearance is implemented. SQL Server/ODBC integration tests remain required, including empty exception TVPs and binary payload transmission. Keep original BINs until full source-to-database verification and backup restore tests are completed.

Tests: python -m unittest discover -s tests -v
