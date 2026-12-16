# Bono

Python 3.12.10 / Windows / SQL Server.

IngestionPipeline owns its steps: DiscoverStints, ReadRaw, PersistRaw. Run only after Nexus has stopped writing. Each numbered BIN is preserved as original bytes in varbinary(max); no decoding, source modification or setup ingestion is performed.

## Setup

1. Install Microsoft ODBC Driver 18 for SQL Server and run python -m pip install -r requirements.txt.
2. Execute sql/schema/createSchema.sql in SQL Server Management Studio, then sql/types/rawSampleCollection.sql and sql/procedures/persistRaw.sql in Bono, in that order.
3. Configure app.config.json. The server "." is a placeholder for a local default instance. Windows integrated authentication is used. Encryption and certificate verification are enabled by default; configure a trusted server certificate. Grant the executing account EXECUTE on dbo.PersistRaw and EXECUTE and REFERENCES on TYPE::dbo.RawSampleCollection.
4. Stop Nexus before running python main.py.

The reusable SqlServer service opens one connection, executes parameterized SQL files, commits or rolls back transactions, and disconnects. PersistRaw sends each batch directly as one table-valued parameter (TVP) to dbo.PersistRaw through sql/execution/persistRaw.sql. The stored procedure exclusively owns INSERT and duplicate/conflict checks. No client-created temporary tables or staging inserts are needed. No PowerShell is required.

Batches commit independently; a failed run can leave earlier batches committed. Re-running skips identical source identities and rejects conflicting data. Do not reuse or rename source directories; the absolute stint path and sample index form the identity. ReadRaw is lazy, so file reading is included in PersistRaw timing. Live SQL Server compatibility and throughput require testing.

Tests: python -m unittest discover -s tests -v
