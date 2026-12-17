#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Tests the reusable SQL Server connection and script execution service.
#=======================================================================================================================
import unittest
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

# Domain
from domain.configuration.databaseConfig import DatabaseConfig
from domain.enums.databaseAuthentication import DatabaseAuthentication
from domain.models.rawSample import RawSample

# Infrastructure
from infrastructure.enums.storedProcedure import StoredProcedure
from infrastructure.services.databaseService import DatabaseService
from infrastructure.models.tableTypes.tableParameter import TableParameter
from infrastructure.models.tableTypes.tableTypeCatalog import TableTypeCatalog

class TestDatabaseService(unittest.TestCase):
  """Tests the service without a live database."""

  #
  @patch("infrastructure.services.databaseService.pyodbc.connect")
  def test_connection(self, connect) -> None:
    """Reuses a connection and closes it explicitly."""

    #
    service = DatabaseService(
      DatabaseConfig(
        ".",
        "Bono",
        120,
        "ODBC Driver 18 for SQL Server",
        True,
        False,
        "",
        DatabaseAuthentication.windows
      )
    )
    service.Connect()
    service.Connect()
    connect.assert_called_once_with(
      "DRIVER={ODBC Driver 18 for SQL Server};SERVER={.};DATABASE={Bono};"
      "Trusted_Connection={yes};Encrypt={yes};TrustServerCertificate={no}",
      autocommit=False,
      timeout=120
    )
    service.Commit()
    service.Rollback()
    connect.return_value.commit.assert_called_once()
    connect.return_value.rollback.assert_called_once()
    service.Disconnect()
    connect.return_value.close.assert_called_once()
    self.assertIsNone(service.connection)

  #
  @patch("infrastructure.services.databaseService.pyodbc.connect")
  def test_execute(self, connect) -> None:
    """Reads SQL from disk and binds the binary parameter."""

    #
    service = DatabaseService(
      DatabaseConfig(
        ".",
        "Bono",
        120,
        "ODBC Driver 18 for SQL Server",
        True,
        False,
        "",
        DatabaseAuthentication.windows
      )
    )
    service.Connect()
    cursor = connect.return_value.cursor.return_value
    cursor.description = (("result",),)
    cursor.fetchall.return_value = [(1,)]
    cursor.nextset.return_value = None

    #
    with TemporaryDirectory() as directory:

      #
      service.config      = DatabaseConfig(
        ".",
        "Bono",
        120,
        "ODBC Driver 18 for SQL Server",
        True,
        False,
        directory,
        DatabaseAuthentication.windows
      )
      service.scriptsPath = Path(service.config.scriptsPath)
      script = service.scriptsPath / StoredProcedure.persistRaw.value
      script.write_text("EXEC dbo.Example ?", encoding="utf-8")
      self.assertEqual(service.Execute(StoredProcedure.persistRaw, (b"abc",)), ((1,),))

    cursor.execute.assert_called_once_with("EXEC dbo.Example ?", (b"abc",))
    cursor.close.assert_called_once()
    connect.return_value.commit.assert_called_once()
    connect.return_value.rollback.assert_not_called()
    service.Disconnect()

  #
  @patch("infrastructure.services.databaseService.pyodbc.connect")
  def test_collection(self, connect) -> None:
    """Passes the entire collection as one ODBC parameter."""

    #
    service = DatabaseService(
      DatabaseConfig(
        ".",
        "Bono",
        120,
        "ODBC Driver 18 for SQL Server",
        True,
        False,
        "",
        DatabaseAuthentication.windows
      )
    )
    service.Connect()
    cursor = connect.return_value.cursor.return_value
    cursor.description = (("insertedCount",),)
    cursor.fetchall.return_value = [(1,)]
    cursor.nextset.return_value = None
    payload = b"\x00\xff\x00"

    #
    records = tuple(
      RawSample(
        "01",
        index,
        f"{index}.bin",
        f"C:/Data/RawData/01/{index}.bin",
        payload,
        len(payload),
        sha256(payload).digest()
      )
      for index in range(100)
    )
    samples = TableParameter(TableTypeCatalog.rawSample, records)

    #
    def ExecuteDriver(sql: str, parameters: tuple[object, ...]) -> None:
      """Simulates pyodbc's outer parameter count check."""
      self.assertEqual(sql.count("?"), len(parameters))
      self.assertIsInstance(parameters, tuple)
      self.assertEqual(len(parameters[0]), 102)

    cursor.execute.side_effect = ExecuteDriver

    #
    with TemporaryDirectory() as directory:

      #
      service.config      = DatabaseConfig(
        ".",
        "Bono",
        120,
        "ODBC Driver 18 for SQL Server",
        True,
        False,
        directory,
        DatabaseAuthentication.windows
      )
      service.scriptsPath = Path(service.config.scriptsPath)
      script = service.scriptsPath / StoredProcedure.persistRaw.value
      script.write_text("{CALL dbo.SPB_ING_MV_RawSamples (?)}", encoding="utf-8")
      self.assertEqual(service.Execute(StoredProcedure.persistRaw, (samples,)), ((1,),))

    #
    cursor.execute.assert_called_once_with(
      "{CALL dbo.SPB_ING_MV_RawSamples (?)}",
      (["TT_ING_MV_RawSamples", "dbo", *[(
        row.stintId, row.sampleIndex, row.fileName, row.sourcePath,
        row.payload, row.byteSize, row.sourceSha256
      ) for row in records]],)
    )
    connect.return_value.commit.assert_called_once()
    connect.return_value.rollback.assert_not_called()
    service.Disconnect()

  #
  @patch("infrastructure.services.databaseService.pyodbc.connect")
  def test_execute_validation_failure(self, connect) -> None:
    """Rolls back when result validation fails."""

    #
    service = DatabaseService(
      DatabaseConfig(
        ".",
        "Bono",
        120,
        "ODBC Driver 18 for SQL Server",
        True,
        False,
        "",
        DatabaseAuthentication.windows
      )
    )
    service.Connect()
    cursor = connect.return_value.cursor.return_value
    cursor.description = (("result",),)
    cursor.fetchall.return_value = [(0,)]
    cursor.nextset.return_value = None

    #
    def ValidateResult(rows: tuple[tuple[object, ...], ...]) -> None:
      """Rejects the returned result."""
      raise ValueError("Invalid result")

    #
    with TemporaryDirectory() as directory:

      #
      service.config      = DatabaseConfig(
        ".",
        "Bono",
        120,
        "ODBC Driver 18 for SQL Server",
        True,
        False,
        directory,
        DatabaseAuthentication.windows
      )
      service.scriptsPath = Path(service.config.scriptsPath)
      script = service.scriptsPath / StoredProcedure.persistRaw.value
      script.write_text("EXEC dbo.Example", encoding="utf-8")

      #
      with self.assertRaises(ValueError):
        service.Execute(StoredProcedure.persistRaw, validateResult=ValidateResult)

    connect.return_value.rollback.assert_called_once()
    connect.return_value.commit.assert_not_called()
    cursor.close.assert_called_once()
    service.Disconnect()

  #
  @patch("infrastructure.services.databaseService.pyodbc.connect")
  def test_execute_many_transaction(self, connect) -> None:
    """Commits successful batches and rolls back failed batches."""

    #
    service = DatabaseService(
      DatabaseConfig(
        ".",
        "Bono",
        120,
        "ODBC Driver 18 for SQL Server",
        True,
        False,
        "",
        DatabaseAuthentication.windows
      )
    )
    service.Connect()
    cursor = connect.return_value.cursor.return_value

    #
    with TemporaryDirectory() as directory:

      #
      service.config      = DatabaseConfig(
        ".",
        "Bono",
        120,
        "ODBC Driver 18 for SQL Server",
        True,
        False,
        directory,
        DatabaseAuthentication.windows
      )
      service.scriptsPath = Path(service.config.scriptsPath)
      script = service.scriptsPath / StoredProcedure.persistRaw.value
      script.write_text("EXEC dbo.Example ?", encoding="utf-8")
      service.ExecuteMany(StoredProcedure.persistRaw, [(1,), (2,)])
      connect.return_value.commit.assert_called_once()
      connect.return_value.rollback.assert_not_called()
      cursor.executemany.side_effect = RuntimeError("Execution failed")

      #
      with self.assertRaises(RuntimeError):
        service.ExecuteMany(StoredProcedure.persistRaw, [(3,)])

    connect.return_value.commit.assert_called_once()
    connect.return_value.rollback.assert_called_once()
    service.Disconnect()

  #
  @patch("infrastructure.services.databaseService.pyodbc.connect")
  def test_commit_failure(self, connect) -> None:
    """Attempts rollback when commit fails."""

    #
    service = DatabaseService(
      DatabaseConfig(
        ".",
        "Bono",
        120,
        "ODBC Driver 18 for SQL Server",
        True,
        False,
        "",
        DatabaseAuthentication.windows
      )
    )
    service.Connect()
    cursor = connect.return_value.cursor.return_value
    cursor.description = None
    cursor.nextset.return_value = None
    connect.return_value.commit.side_effect = RuntimeError("Commit failed")

    #
    with TemporaryDirectory() as directory:

      #
      service.config      = DatabaseConfig(
        ".",
        "Bono",
        120,
        "ODBC Driver 18 for SQL Server",
        True,
        False,
        directory,
        DatabaseAuthentication.windows
      )
      service.scriptsPath = Path(service.config.scriptsPath)
      script = service.scriptsPath / StoredProcedure.persistRaw.value
      script.write_text("EXEC dbo.Example", encoding="utf-8")

      #
      with self.assertRaises(RuntimeError):
        service.Execute(StoredProcedure.persistRaw)

    connect.return_value.rollback.assert_called_once()
    service.Disconnect()

  #
  @patch("infrastructure.services.databaseService.pyodbc.connect")
  def test_invalid_procedure(self, connect) -> None:
    """Rejects arbitrary strings and paths before executing SQL."""

    #
    service = DatabaseService(
      DatabaseConfig(
        ".",
        "Bono",
        120,
        "ODBC Driver 18 for SQL Server",
        True,
        False,
        "",
        DatabaseAuthentication.windows
      )
    )
    service.Connect()

    #
    with self.assertRaises(TypeError):
      service.Execute("SPB_ING_MV_RawSamples.sql")

    #
    with self.assertRaises(TypeError):
      service.ExecuteMany(Path("SPB_ING_MV_RawSamples.sql"), [(1,)])

    connect.return_value.cursor.assert_not_called()
    connect.return_value.commit.assert_not_called()
    self.assertEqual(connect.return_value.rollback.call_count, 2)
    service.Disconnect()

  #
  def test_configured_scripts_path(self) -> None:
    """Loads scripts from the configured directory."""

    #
    with TemporaryDirectory() as directory:

      #
      config  = DatabaseConfig(
        ".",
        "Bono",
        120,
        "ODBC Driver 18 for SQL Server",
        True,
        False,
        directory,
        DatabaseAuthentication.windows
      )
      service = DatabaseService(config)
      script  = Path(directory) / StoredProcedure.persistRaw.value
      script.write_text("EXEC dbo.SPB_ING_MV_RawSamples", encoding="utf-8")
      self.assertEqual(service.LoadScript(StoredProcedure.persistRaw), "EXEC dbo.SPB_ING_MV_RawSamples")

  #
  def test_missing_scripts_path(self) -> None:
    """Rejects an unconfigured scripts directory."""

    #
    service = DatabaseService(
      DatabaseConfig(
        ".",
        "Bono",
        120,
        "ODBC Driver 18 for SQL Server",
        True,
        False,
        "",
        DatabaseAuthentication.windows
      )
    )

    #
    with self.assertRaises(ValueError):
      service.LoadScript(StoredProcedure.persistRaw)

  #
  def test_invalid_table_row(self) -> None:
    """Rejects a row that does not match the table definition."""

    #
    with self.assertRaises(TypeError):
      TableParameter(TableTypeCatalog.rawSample, ("invalid",))

  #
  def test_raw_table_list_rejected(self) -> None:
    """Rejects untyped lists at the database boundary."""

    #
    service = DatabaseService(
      DatabaseConfig(
        ".",
        "Bono",
        120,
        "ODBC Driver 18 for SQL Server",
        True,
        False,
        "",
        DatabaseAuthentication.windows
      )
    )

    #
    with self.assertRaises(TypeError):
      service.SerializeParameter(["TT_ING_MV_RawSamples", "dbo"])
