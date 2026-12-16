#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Tests raw persistence and transaction lifecycle using a simulated database service.
#=======================================================================================================================
import unittest
from unittest.mock import Mock

from domain.configuration.databaseConfig import DatabaseConfig
from domain.models.rawSample import RawSample
from infrastructure.steps.Ingestion.persistRaw import PersistRaw


class TestPersistRaw(unittest.TestCase):
  """Tests persistence without requiring a live SQL Server."""

  #
  def test_batches(self) -> None:
    """Passes original bytes and commits each batch."""
    step   = PersistRaw(DatabaseConfig(".", "Bono", 120))
    sample = RawSample("01", "root/01", 1, "001.bin", b"\x00\xff")
    step.sqlServer = Mock()
    step.sqlServer.Execute.side_effect = [((1,),), ((0,),)]
    self.assertEqual(step.Process(iter([(sample,), (sample,)])), 1)
    self.assertEqual(step.sqlServer.Commit.call_count, 2)
    step.sqlServer.Execute.assert_called_with(
      step.scriptsPath / "persistRaw.sql",
      (["RawSampleCollection", "dbo", ("root/01", 1, "01", "001.bin", b"\x00\xff")],)
    )
    self.assertEqual(step.sqlServer.Execute.call_count, 2)
    step.sqlServer.ExecuteMany.assert_not_called()
    step.sqlServer.Disconnect.assert_called_once()

  #
  def test_rollback(self) -> None:
    """Rolls back a failed batch and closes the connection."""
    step   = PersistRaw(DatabaseConfig(".", "Bono", 120))
    sample = RawSample("01", "root/01", 1, "001.bin", b"abc")
    step.sqlServer = Mock()
    step.sqlServer.Execute.side_effect = RuntimeError("Database error")

    #
    with self.assertRaises(RuntimeError):
      step.Process(iter([(sample,)]))

    step.sqlServer.Rollback.assert_called_once()
    step.sqlServer.Commit.assert_not_called()
    step.sqlServer.Disconnect.assert_called_once()
