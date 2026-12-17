# Bono

Python 3.12.10 / Windows / SQL Server / pyodbc.

Bono archives each original BIN as one row in dbo.ING_MV_RawSamples. No decoding, normalization or splitting occurs. Each row contains complete bytes, original path, size and SHA-256. Batches are verified against stored bytes before commit. Existing identical files are verified again; conflicting paths fail without overwrite. Never deletes source files. Run only while Nexus is stopped.

## Database prerequisites

Database provisioning is managed outside this repository. Before running Bono, an administrator must provision dbo.ING_MV_RawSamples with the binary archive schema, dbo.TT_ING_MV_RawSamples and dbo.SPB_ING_MV_RawSamples in the database configured in app.config.json. Existing relational archives must be preserved and original BINs reimported; do not assume relational rows can reconstruct the original bytes.

Only runtime stored procedure invocation scripts are maintained in sql/execution, named exactly after their physical stored procedure (e.g., sql/execution/SPB_ING_MV_RawSamples.sql). Bono does not create or modify database objects.

Configure the SQL connection and install requirements.txt and ODBC Driver 18. For a trusted local development instance only, trustServerCertificate may be enabled if necessary.

## Verification

The procedure compares complete payloads, sizes and SHA-256 before the application commits. A successful batch log indicates a committed verified batch. Before manually deleting originals, verify all files are covered, independently compare hashes and test backup restoration. A conflicting source path is rejected; do not reuse capture directories for unrelated sessions.

Logs: C:/Data/Logs/Bono_YYYY-MM-DD.log.

Tests: python -m unittest discover -s tests -v
