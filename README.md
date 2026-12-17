# Bono

Python 3.12.10 / Windows / SQL Server / pyodbc.

Bono archives each original BIN as one row in dbo.RawSample. No decoding, normalization or splitting occurs. Each row contains complete bytes, original path, size and SHA-256. Batches are verified against stored bytes before commit. Existing identical files are verified again; conflicting paths fail without overwrite. Never deletes source files. Run only while Nexus is stopped.

## Deploy

Back up the existing database first. Select the database configured in app.config.json in SSMS. Execute in order:

1. sql/schema/createSchema.sql
2. sql/types/rawBinaryCollection.sql
3. sql/procedures/persistRaw.sql

The schema script renames the previous relational RawSample to RawSampleRelationalLegacy when necessary. Existing relational tables and data remain untouched, including foreign keys to the renamed table. Old rows cannot be assumed to reconstruct original BINs: reimport originals. No database is automatically selected or created.

Configure the SQL connection and install requirements.txt and ODBC Driver 18. For a trusted local development instance only, trustServerCertificate may be enabled if necessary.

## Verification

The procedure compares complete payloads, sizes and SHA-256 before the application commits. A successful batch log indicates a committed verified batch. Before manually deleting originals, verify all files are covered, independently compare hashes and test backup restoration. A conflicting source path is rejected; do not reuse capture directories for unrelated sessions.

Logs: C:/Data/Logs/Bono_YYYY-MM-DD.log.

Tests: python -m unittest discover -s tests -v
