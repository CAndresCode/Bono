#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Tests the relational persistence contract.
#=======================================================================================================================
import struct
import unittest
from pathlib import Path
from unittest.mock import Mock

from domain.configuration.databaseConfig import DatabaseConfig
from domain.models.rawBatch import RawBatch
from domain.models.stintSource import StintSource
from infrastructure.services.ams2Decoder import Ams2Decoder
from infrastructure.steps.Ingestion.persistRaw import PersistRaw


class TestPersistRaw(unittest.TestCase):
  """Verifies TVP calls and transaction checks."""

  #
  def test_batch(self) -> None:
    """Commits only after the expected verified count."""
    payload = bytearray(20700)
    struct.pack_into("<I", payload, 0, 14)
    sample, wheels, participants, exceptions = Ams2Decoder().Decode(bytes(payload), 1, "001.bin")
    batch = RawBatch(StintSource("01", Path("01")), (sample,), wheels, participants, exceptions)
    step  = PersistRaw(DatabaseConfig(".", "Bono", 120))
    step.sqlServer = Mock()
    step.sqlServer.Execute.return_value = ((1, 1),)
    self.assertEqual(step.Process(iter([batch])), 1)
    step.sqlServer.Execute.assert_called_once()
    step.sqlServer.Commit.assert_called_once()
    step.sqlServer.Disconnect.assert_called_once()

    step.sqlServer.reset_mock()
    step.sqlServer.Execute.return_value = ((1, 0),)

    #
    with self.assertRaises(ValueError):
      step.Process(iter([batch]))

    step.sqlServer.Rollback.assert_called_once()
    step.sqlServer.Commit.assert_not_called()
