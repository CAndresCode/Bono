# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Bulk-loads unchanged binary samples in a SQL Server transaction.
$ErrorActionPreference = 'Stop'
$connection = $null
$transaction = $null
$bulk = $null
try {
  $request = [Console]::In.ReadToEnd() | ConvertFrom-Json
  $builder = New-Object System.Data.SqlClient.SqlConnectionStringBuilder
  $builder.DataSource = $request.server
  $builder.InitialCatalog = $request.database
  $builder.IntegratedSecurity = $true
  $builder.ConnectTimeout = $request.timeoutSeconds
  $connection = New-Object System.Data.SqlClient.SqlConnection($builder.ConnectionString)
  $connection.Open()
  $transaction = $connection.BeginTransaction([System.Data.IsolationLevel]::Serializable)
  $command = $connection.CreateCommand()
  $command.Transaction = $transaction
  $command.CommandTimeout = $request.timeoutSeconds
  $command.CommandText = 'CREATE TABLE #RawBatch (stintPath nvarchar(400) COLLATE Latin1_General_100_BIN2 NOT NULL, sampleIndex bigint NOT NULL, stintId nvarchar(64) NOT NULL, fileName nvarchar(255) NOT NULL, payload varbinary(max) NOT NULL, PRIMARY KEY (stintPath, sampleIndex));'
  [void]$command.ExecuteNonQuery()
  $table = New-Object System.Data.DataTable
  [void]$table.Columns.Add('stintPath', [string])
  [void]$table.Columns.Add('sampleIndex', [long])
  [void]$table.Columns.Add('stintId', [string])
  [void]$table.Columns.Add('fileName', [string])
  [void]$table.Columns.Add('payload', [byte[]])
  foreach ($sample in $request.samples) {
    $row = $table.NewRow()
    $row.stintPath = $sample.stintPath
    $row.sampleIndex = [long]$sample.sampleIndex
    $row.stintId = $sample.stintId
    $row.fileName = $sample.fileName
    $row.payload = [Convert]::FromBase64String($sample.payload)
    [void]$table.Rows.Add($row)
  }
  $bulk = New-Object System.Data.SqlClient.SqlBulkCopy($connection, [System.Data.SqlClient.SqlBulkCopyOptions]::Default, $transaction)
  $bulk.DestinationTableName = '#RawBatch'
  $bulk.BulkCopyTimeout = $request.timeoutSeconds
  $bulk.WriteToServer($table)
  $command.CommandText = @'
IF EXISTS (
  SELECT 1 FROM #RawBatch b
  JOIN dbo.RawSample r WITH (UPDLOCK, HOLDLOCK)
    ON r.stintPath = b.stintPath AND r.sampleIndex = b.sampleIndex
  WHERE DATALENGTH(r.payload) <> DATALENGTH(b.payload)
     OR r.payload <> b.payload OR r.fileName <> b.fileName OR r.stintId <> b.stintId
)
  THROW 50001, 'Source identity already exists with different data.', 1;
INSERT dbo.RawSample (stintPath, sampleIndex, stintId, fileName, payload)
SELECT b.stintPath, b.sampleIndex, b.stintId, b.fileName, b.payload
FROM #RawBatch b
WHERE NOT EXISTS (
  SELECT 1 FROM dbo.RawSample r WITH (UPDLOCK, HOLDLOCK)
  WHERE r.stintPath = b.stintPath AND r.sampleIndex = b.sampleIndex
);
SELECT @@ROWCOUNT;
'@
  $inserted = $command.ExecuteScalar()
  $transaction.Commit()
  [Console]::WriteLine($inserted)
} catch {
  if ($null -ne $transaction) {
    try { $transaction.Rollback() } catch {}
  }
  [Console]::Error.WriteLine($_.ToString())
  exit 1
} finally {
  if ($null -ne $bulk) { $bulk.Close() }
  if ($null -ne $connection) { $connection.Dispose() }
}
