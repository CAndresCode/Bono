# Bono

Python 3.12.10 / Windows / SQL Server / pyodbc.

Bono archives each original BIN as one row in dbo.ING_MV_RawSamples. No decoding, normalization or splitting occurs. Each row contains complete bytes, original path, size and SHA-256. Batches are verified against stored bytes before commit. Existing identical files are verified again; conflicting paths fail without overwrite. Never deletes source files. Run only while Nexus is stopped.

## Database prerequisites

Before running Bono, back up any existing Bono database and execute the single commented installation script `ddbb/createDatabase.sql` manually in SSMS, with an account authorized to create the database and its objects. It creates the default database Bono if absent, creates dbo.ING_MV_RawSamples and dbo.TT_ING_MV_RawSamples if absent, and creates or updates dbo.SPB_ING_MV_RawSamples. It never drops existing data. If the configured database name differs, adapt the database name in the installation script before execution. Existing incompatible target objects require an explicit migration; do not drop them to force installation. Existing relational archives must be preserved and original BINs reimported; do not assume relational rows can reconstruct the original bytes.

The `ddbb/` installation script is never executed by Bono. Only runtime stored procedure invocation scripts are maintained in sql, named exactly after their physical stored procedure (e.g., sql/SPB_ING_MV_RawSamples.sql). Bono does not create or modify database objects.

Configure the SQL connection and install requirements.txt and ODBC Driver 18. For a trusted local development instance only, trustServerCertificate may be enabled if necessary.

## Verification

The procedure compares complete payloads, sizes and SHA-256 before the application commits. A successful batch log indicates a committed verified batch. Before manually deleting originals, verify all files are covered, independently compare hashes and test backup restoration. A conflicting source path is rejected; do not reuse capture directories for unrelated sessions.

Logs: C:/Data/Logs/Bono_YYYY-MM-DD.log.

Tests: python -m unittest discover -s tests -v

Database models are grouped under `infrastructure/models/tableTypes/`, `infrastructure/models/storedProcedures/parameters/` and `infrastructure/models/storedProcedures/results/`. Each stored procedure returns an explicit typed result; its mapping is owned by the corresponding result model.
