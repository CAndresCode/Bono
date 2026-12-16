#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Tests raw persistence batch consumption with a simulated SQL adapter.
#=======================================================================================================================
import unittest
from unittest.mock import Mock

from domain.configuration.databaseConfig import DatabaseConfig
from domain.models.rawSample import RawSample
from infrastructure.steps.Ingestion.persistRaw import PersistRaw


class TestPersistRaw(unittest.TestCase):
  """Tests persistence without requiring SQL Server."""

  #
  def test_batches(self) -> None:
    """Passes unchanged samples to the storage adapter."""
    step   = PersistRaw(DatabaseConfig(".", "Bono", 120))
    sample = RawSample("01", "root/01", 1, "001.bin", b"\x00\xff")
    step.storage = Mock()
    step.storage.Persist.side_effect = [1, 0]
    self.assertEqual(step.Process(iter([(sample,), (sample,)])), 1)
    self.assertEqual(step.storage.Persist.call_count, 2)
    step.storage.Persist.assert_called_with((sample,))
