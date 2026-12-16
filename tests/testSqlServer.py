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
from infrastructure.services.sqlServer import SqlServer


class TestSqlServer(unittest.TestCase):
  """Tests the service without a live database."""

  #
  @patch("infrastructure.services.sqlServer.pyodbc.connect")
  def test_connection(self, connect) -> None:
    """Reuses a connection and closes it explicitly."""
    service = SqlServer(DatabaseConfig(".", "Bono", 120))
    service.Connect()
    service.Connect()
    connect.assert_called_once()
    service.Commit()
    service.Rollback()
    connect.return_value.commit.assert_called_once()
    connect.return_value.rollback.assert_called_once()
    service.Disconnect()
    connect.return_value.close.assert_called_once()
    self.assertIsNone(service.connection)

  #
  @patch("infrastructure.services.sqlServer.pyodbc.connect")
  def test_execute(self, connect) -> None:
    """Reads SQL from disk and binds the binary parameter."""
    service = SqlServer(DatabaseConfig(".", "Bono", 120))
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
