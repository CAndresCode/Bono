# Bono

Python 3.12.10 / Windows / SQL Server.

IngestionPipeline owns its steps: DiscoverStints, ReadRaw, PersistRaw.
Run only after Nexus has stopped and finished writing. No completion marker exists; Bono cannot prove a stint has ended. The source remains read-only. Each numbered BIN is read as original bytes, batched, and persisted as varbinary(max). No decoding or setup ingestion is performed.

## Setup

1. Create the Bono database and table using database/createSchema.sql in SQL Server Management Studio.
2. Configure storage and database settings in app.config.json. The default server "." is a placeholder for the local default instance. Windows integrated authentication is used; grant the executing Windows account SELECT and INSERT on dbo.RawSample.
3. Ensure Windows PowerShell 5.1 and its built-in System.Data.SqlClient are available. No Python package is required. Local execution policy must permit the script.
4. Stop Nexus before running python main.py.

Batches are committed independently; a failed run may have committed earlier batches. Re-running skips identical source identities and rejects conflicting data. Do not reuse or rename source directories; the absolute stint path and sample index form the identity. No source files are removed. ReadRaw returns a lazy iterator, so actual file reading occurs during PersistRaw and is included in its duration. The initial adapter starts one PowerShell process per batch; performance and live SQL compatibility require testing.

Tests: python -m unittest discover -s tests -v
