# NexusRaw development standards

## Architecture and scope
- Bono ingestion archives each source BIN byte-for-byte as one row in dbo.ING_MV_RawSamples. Do not decode, split or normalize its payload during ingestion. Persist size and SHA-256, verify stored bytes transactionally and never delete source files automatically. Analytical decoding belongs to a later stage.
- Target Python 3.12.10 on Windows. Follow Clean Architecture and SOLID.
- Refactor incrementally; preserve existing behavior unless explicitly approved. Formatting-only retroactive passes must preserve the existing architecture, component responsibilities, pipeline construction, public contracts (except approved naming conventions), and execution order. Report architectural or functional violations separately; do not correct them without explicit approval.
- Discuss architectural decisions before implementation. Do not introduce unnecessary abstractions or dependencies.
- SetupPipeline runs once per stint generation in a secondary thread. Preserve original screenshots. RapidOCR and ONNX Runtime are approved for setup recognition.
- Inspect current source before changing it. Provide complete classes when requested.
- Keep domain independent of infrastructure. Infrastructure organization: configuration/, enums/, models/, services/, steps/Nexus/, steps/Setup/; retain logging/ for logging-specific infrastructure.
- WaitResult belongs in infrastructure/enums; Kernel32 and ShutdownSignal belong in infrastructure/services. Kernel32 encapsulates native Windows APIs; ShutdownSignal consumes Kernel32 and receives its event name via its constructor.

## Python conventions
- Organize imports into contiguous groups in this order: Python standard library, third-party packages, Domain, Application, and Infrastructure. Separate groups with one blank line and label each project-layer group with its exact standalone comment (# Domain, # Application, # Infrastructure). Keep all imports from the same layer together, regardless of component type; omit empty groups. Preserve multiline import syntax and required dependency relationships.
- A Python file must define at most one class. This rule includes nested classes, enums, dataclasses, and test helpers. Files may contain no classes.
- Use exactly two spaces per indentation level, including docstrings; no tabs.
- Use 120 characters as the maximum Python source line length, including indentation. Columns 80 and 100 are visual guides, not mandatory wrapping thresholds. Preserve required external literals and existing file-header separators when splitting would change their meaning.
- Format function and method declarations, function and method calls, and class instantiations across multiple lines whenever the single-line form exceeds 120 characters or contains more than three parameters or arguments. Exclude implicit self and cls parameters from the declaration count; count each explicitly supplied positional, keyword, unpacked or variadic argument as one argument. Apply the rule independently to nested calls.
- In multiline declarations and calls, keep the opening parenthesis on the initial line, place each parameter or argument on its own line indented exactly two spaces beyond the initial line, and align the closing parenthesis with the initial line indentation. Keep return annotations and the declaration colon on the closing line. Preserve existing keyword assignment alignment conventions and parameter order. Do not add a trailing comma after the final argument or parameter unless required by Python syntax. Wrap nested calls and other long expressions with implicit continuation where possible, preserving semantics and avoiding artificial temporary variables solely for formatting.
- Use lowerCamelCase for component filenames, including test filenames. Use PascalCase for classes, functions and methods.
- All project-owned variables, parameters, attributes, constants and enum members must use lowerCamelCase, for example `myVar`, `stintId`, and `capturePath`. Do not use underscores as visibility prefixes or word separators. Encapsulation must follow component responsibilities and architectural boundaries.
- Precede every function and method definition, including the first method of a class and nested functions, with one blank line followed by a standalone # at the definition indentation, immediately before the signature (or its first decorator).
- Preserve names required by Python, external libraries and existing external contracts, such as `__init__`, `__enter__`, `__exit__`, `__name__`, `__init__.py`, `emit`, `close`, unittest `test_*` methods and native API names. Preserve language syntax such as the wildcard in `case _`.
- Precede every `if`, `for`, `while`, `try`, `with` and `match` statement, including asynchronous variants and nested blocks, with a blank line followed by a standalone `#` at the statement indentation. Place directly related declarations, assignments and preparatory instructions after the separator and before the control statement, with no intervening blank lines. Continuation clauses (`elif`, `else`, `except`, `finally`, `case`) are part of the same structure and must not have independent separators. Preserve execution order and alignment within each logical block. This rule applies to block statements, not conditional expressions or comprehensions.
- Use type annotations. Write documentation in English using Google-style docstrings, with two-space indentation levels.
- In every multiline function or method declaration, align parameter type annotations vertically using the same two-space tab-stop rule as adjacent annotated declarations. Exclude unannotated self, cls and positional/keyword separators from the alignment calculation. Preserve parameter names, types, defaults, order and commas; align default assignment operators where multiple defaults occur at the same indentation.
- In a block of adjacent type-annotated declarations at the same indentation, align all types at the first two-space tab stop strictly after the position immediately following the rightmost colon, leaving at least one space. Insert spaces after each colon to reach that column. Keep declarations separated by blank lines in independent blocks.
- Treat every assignment or initialized variable declaration whose right-hand expression spans multiple physical lines as an independent visual block. Precede it with one blank line followed by a standalone # at the assignment indentation, immediately before the assignment. Apply this rule to consecutive multiline assignments, including constructors, function calls, comprehensions and collection literals. Do not insert duplicate separators if one already exists. Keep nested arguments and expressions within the same assignment block; do not insert separators between them. Ordinary consecutive single-line assignments retain the existing alignment rules. When an assignment is directly associated with a following control statement, preserve its existing control-block separator without duplicating it.
- In a block of consecutive assignments at the same indentation, align the assignment operators at the first two-space tab stop strictly after the longest left-hand side, including any type annotation. Insert spaces before each assignment operator. A blank line separates independent blocks.
- Every Python source file must have a header with author, creation date and purpose. Preserve existing author and creation date when editing.
- Avoid magic numbers, unnecessary module globals and mutable class-level state. Keep intrinsic constants with their owning component; externalize genuinely configurable values.

## Typed models and architectural ownership
- Represent entities with known structures using explicitly typed classes or dataclasses. Access entity properties through attributes rather than string-based dictionary keys.
- Dictionaries are permitted for typed indexed collections, serialization, deserialization and external interfaces that explicitly require them. Convert external representations to typed models at the boundary when internal code needs their fixed fields.
- Every class, model, enum and data structure must comply with Clean Architecture and SOLID. Each component belongs to the layer responsible for its concept; dependencies point toward inner layers.
- Prefer dataclasses for data-oriented models and conventional classes for behavior-oriented components. Avoid unnecessary models, abstractions, intermediate layers and duplicated representations.

## Database Naming Conventions (SQL Server)

All database objects MUST reside in the `dbo` schema and follow these strict naming conventions:
* **All prefixes** (`<MOD>`, `<TYPE>`, stored procedure action prefixes, constraint/index prefixes) MUST be in **UPPERCASE**.
* **Entity/table names** MUST be in **`PascalCase`** and always in **plural** (e.g., `VENT_MA_OlaKeAse`, `SAL_MA_Customers`).

### 1. Tables
Pattern: `<MOD>_<TYPE>_<PluralEntity>`

* **Module (`<MOD>`):** 3–4 letter **UPPERCASE** code representing the application module (e.g., `GEN`, `SEC`, `VENT`, `SAL`, `INV`, `PUR`, `FIN`, `HRR`).
* **Table Type (`<TYPE>`):** 2-letter **UPPERCASE** prefix:
  * `MA` — Master Data (core business entities; e.g., `VENT_MA_Clientes`, `VENT_MA_OlaKeAse`).
  * `PM` — Parametric / Reference Data (catalogs, lookups, configurations; e.g., `GEN_PM_Monedas`, `VENT_PM_EstadosPedido`).
  * `MV` — Movement / Transactional Data (events over time; e.g., `VENT_MV_Pedidos`, `VENT_MV_PedidoDetalles`).
  * `LG` — Logs / Audit Data (history, bitácoras, error logs; e.g., `SEC_LG_IntentosLogin`).
  * `ST` — Staging / Temporary Data (ETL, imports, batch processing; e.g., `INV_ST_ImportacionStock`).

### 2. Stored Procedures
Do NOT use `sp_` or `usp_`. Use **UPPERCASE** action-specific prefixes followed by the target table or process name (`PascalCase` for the entity/qualifier):

Pattern: `<PREFIX>_<MOD>_<TYPE>_<PluralEntity>[_<Qualifier>]`

* `SPI_` — **Insert** (create a new record; e.g., `SPI_VENT_MA_Clientes`).
* `SPU_` — **Update** (modify an existing record; e.g., `SPU_VENT_MA_Clientes`).
* `SPD_` — **Delete** (physical or logical delete; append `_Soft` if both exist; e.g., `SPD_VENT_MV_Pedidos`).
* `SPG_` — **Get / Select** (read operations; add `PascalCase` qualifier such as `_ById`, `_List`, `_Search`; e.g., `SPG_VENT_MA_Clientes_ById`).
* `SPM_` — **Merge / Upsert** (insert if not exists, otherwise update; e.g., `SPM_VENT_MA_Clientes`).
* `SPB_` — **Bulk / Batch** (mass inserts, ETL, sync from `ST_` tables; e.g., `SPB_INV_ST_ImportacionStock`).
* `SPR_` — **Report** (reporting, BI, heavy read-only queries; e.g., `SPR_VENT_VentasMensuales`).
* `SPE_` — **Execute / Process** (multi-table business workflows; e.g., `SPE_VENT_Pedido_Checkout`).

### 3. Constraints, Indexes & Keys
* **Primary Key:** `PK_<TableName>` (e.g., `PK_VENT_MA_Clientes`).
* **Foreign Key:** `FK_<ChildTable>_<ParentTable>_<ColumnName>` (e.g., `FK_VENT_MV_Pedidos_VENT_MA_Clientes_ClienteId`).
* **Non-Clustered Index:** `IX_<TableName>_<ColumnNames>` (e.g., `IX_VENT_MV_Pedidos_FechaPedido`).
* **Unique Constraint:** `UQ_<TableName>_<ColumnNames>` (e.g., `UQ_VENT_MA_Clientes_Email`).
* **Check Constraint:** `CK_<TableName>_<Rule>` (e.g., `CK_VENT_MV_Pedidos_TotalPositivo`).
* **Default Constraint:** `DF_<TableName>_<ColumnName>` (e.g., `DF_VENT_MV_Pedidos_Activo`).

### 4. Bono ingestion contract
* Use module code `ING` for ingestion and `MV` for durable archived samples (not temporary staging).
* The binary archive table is `dbo.ING_MV_RawSamples`; the batch procedure is `dbo.SPB_ING_MV_RawSamples`.
* User-defined table types use `TT_<MOD>_<TYPE>_<PluralEntity>`; the binary TVP is `dbo.TT_ING_MV_RawSamples`. This supplements the conventions above for table types.
* Python models, enums and Python filenames retain Python naming conventions. Runtime SQL execution filenames MUST exactly match the physical stored procedure name, including its uppercase prefixes and PascalCase entity, followed by `.sql` (e.g., `SPB_ING_MV_RawSamples.sql`). The StoredProcedure enum value MUST match that filename. Physical database identifiers are not configurable values.
* Maintain exactly one complete, commented database installation script in the root `ddbb/` directory: `ddbb/createDatabase.sql`. This script is executed manually by the database administrator, never by Bono.

## Database transactions
- At the pyodbc boundary, pass the complete outer parameter tuple as a single argument to cursor.execute(sql, parameters); never unpack it with * because a single TVP sequence may be interpreted as multiple scalar arguments. Test single-TVP batches with nonempty rows.
- Log contextual failures at intermediate layers without repeating tracebacks; the application-level exception handler owns the full traceback.
- Organize infrastructure database models by responsibility: `infrastructure/models/tableTypes/` contains TVP definitions, catalog and parameter wrappers; `infrastructure/models/storedProcedures/parameters/` contains procedure-specific input contracts; `infrastructure/models/storedProcedures/results/` contains procedure-specific output contracts and their row mappings. Keep general connection and driver-boundary models separate. Reuse domain row models when their contract matches the TVP; do not duplicate models unnecessarily.
- Every stored procedure MUST return explicit information through a documented result set, including insert, update, delete and batch operations. Each procedure MUST have its own strongly typed result model and mapping from driver rows in `storedProcedures/results/`. Reject malformed results before committing. Steps consume the typed model; procedure-specific positional row mapping must not reside in steps or the generic DatabaseService. Do not use a result-discarding execution path for application procedures.
- Model procedure-specific arguments and results with typed dataclasses. Convert external positional result rows at the persistence boundary. Register table definitions only in TableTypeCatalog; DatabaseService must not enumerate telemetry-specific table types.
- Identify table types with TableType enum members using auto(). Centralize physical schema, name and row model in immutable generic TableTypeDefinition instances in TableTypeCatalog. These are persistence contracts, not configurable settings.
- Pass TVPs as generic TableParameter models with validated row types. Only DatabaseService may serialize them to the driver-specific representation. Never construct heterogeneous TVP lists in steps.
- Register every callable stored procedure in the StoredProcedure enum in infrastructure/enums/storedProcedure.py. Its value identifies the SQL execution script. DatabaseService.Execute and ExecuteMany must accept enum members only; callers must not pass raw procedure names, SQL strings or script paths. DatabaseService resolves execution scripts internally using database.scriptsPath from app.config.json. Relative paths are resolved against the configuration file directory; absolute paths are supported. Do not hardcode the SQL scripts directory in application code.
- All database executions must use explicit transaction management with autocommit disabled. DatabaseService owns commit and rollback for Execute and ExecuteMany; callers must not commit or roll back these operations separately.
- Commit only after successful execution, result retrieval and any required result validation. Roll back on failure, including commit failure where possible, and propagate the error. A batch executed through ExecuteMany is one transaction.
- Stored procedures must propagate errors and must not independently commit a transaction owned by DatabaseService. Keep SQL statements in dedicated SQL files.

## Configuration and logging
- Consolidate database provisioning DDL (database, tables, table types, functions, stored procedure definitions and constraints) into the single commented `ddbb/createDatabase.sql` script at repository root. Keep runtime SQL invocation scripts separately under `sql/`, registered in StoredProcedure. Database provisioning is manual and independent of application execution. Never create, alter or drop database objects from Bono. Installation scripts must preserve existing data and must not silently drop or replace incompatible objects. Physical schema and type names remain structural contracts.
- All operating settings are required in app.config.json; do not duplicate them with silent defaults in configuration models. Keep protocol sizes, offsets, physical SQL identifiers and mandatory transaction behavior in their owning components. Use enums for binary field types, record scopes and process exit codes.
- Configure application diagnostics logger names and message templates through the diagnostics node; use dictConfig for logging levels, handlers and formatting. Bootstrap errors before configuration is loaded may use a fixed diagnostic message.
- app.config.json is the single configuration source for Python and NexusLauncher.ps1.
- Use camelCase for NexusRaw-owned JSON keys, including lifecycle.shutdownEventName. Preserve externally defined keys and keyword arguments required by Python, dictConfig and native APIs. Preserve the existing benchmark report schema for compatibility with historical results.
- Configure logging through logging.config.dictConfig(); do not map logging configuration into AppConfig.
- Keep logging lifecycle and rotation responsibilities within logging infrastructure, not the telemetry pipeline.
- Use a single NexusRaw daily destination by default; emit one DEBUG start/end pair per step per stint generation, not per acquisition iteration. Render game and pit states as descriptive enum names.
- Use configurable section separators (default width 118, maximum width 180) at stint start and finish, including graceful shutdown. Use the assigned persistence directory identifier in finish messages when available. Do not add blank lines after stint separators; retain the blank line after the session footer only. Keep formatting in the logging handler.
- Launch the PowerShell monitor invisibly through NexusLauncher.vbs in the interactive AMS2 user session.
- Preserve daily log headers and footers, including rollover during idle periods and graceful shutdown.

## Workflow and verification
- main is stable; develop is the integration branch; use refactor/*, feature/* or fix/* branches for isolated changes.
- Review changes and obtain approval for architectural decisions before implementing them. Do not merge into stable branches without approval.
- Keep commits focused. Run relevant tests (python -m unittest discover -s tests -v) and report results and limitations accurately.
- Validate native Windows APIs, PowerShell and live AMS2 acquisition on Windows; do not claim these were tested when they were not.

## Coding standards enforcement
- All coding standards apply to the entire codebase, including existing source files.
- Whenever a standard is added or modified, review the entire repository and update all affected source files.
- Preserve functional behavior when applying coding standards; report any exceptions or changes requiring architectural approval.
- Keep formatting and convention changes separate from functional changes through dedicated commits.

## Standard Library First

Always prioritize the Python Standard Library over third-party dependencies. External libraries must only be introduced when the Standard Library cannot adequately satisfy a requirement or when measurable technical benefits justify their adoption.

Any external dependency must be evaluated in terms of performance, security, maintainability, compatibility, and deployment complexity, and must receive explicit approval before implementation.
