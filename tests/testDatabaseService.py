#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Tests the reusable SQL Server connection and script execution service.
#=======================================================================================================================
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from domain.configuration.databaseConfig import DatabaseConfig
from infrastructure.services.databaseService import DatabaseService


class TestDatabaseService(unittest.TestCase):
  """Tests the service without a live database."""

  #
  @patch("infrastructure.services.databaseService.pyodbc.connect")
  def test_connection(self, connect) -> None:
    """Reuses a connection and closes it explicitly."""
    service = DatabaseService(DatabaseConfig(".", "Bono", 120))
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
    service = DatabaseService(DatabaseConfig(".", "Bono", 120))
    service.Connect()
    cursor = connect.return_value.cursor.return_value
    cursor.description = (("result",),)
    cursor.fetchall.return_value = [(1,)]

    #
    with TemporaryDirectory() as directory:
      script = Path(directory) / "execute.sql"
      script.write_text("EXEC dbo.Example ?", encoding="utf-8")
      self.assertEqual(service.Execute(script, (b"abc",)), ((1,),))

    cursor.execute.assert_called_once_with("EXEC dbo.Example ?", b"abc")
    cursor.close.assert_called_once()
    service.Disconnect()

  #
  @patch("infrastructure.services.databaseService.pyodbc.connect")
  def test_collection(self, connect) -> None:
    """Passes the entire collection as one ODBC parameter."""
    service = DatabaseService(DatabaseConfig(".", "Bono", 120))
    service.Connect()
    cursor = connect.return_value.cursor.return_value
    cursor.description = (("insertedCount",),)
    cursor.fetchall.return_value = [(1,)]
    samples = ["RawSampleCollection", "dbo", ("root/01", 1, "01", "001.bin", b"abc")]

    #
    with TemporaryDirectory() as directory:
      script = Path(directory) / "execute.sql"
      script.write_text("{CALL dbo.PersistRaw (?)}", encoding="utf-8")
      self.assertEqual(service.Execute(script, (samples,)), ((1,),))

    cursor.execute.assert_called_once_with("{CALL dbo.PersistRaw (?)}", samples)
    service.Disconnect()
