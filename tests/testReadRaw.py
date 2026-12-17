#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Tests V14 decoding and bounded reads.
#=======================================================================================================================
import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

# Domain
from domain.configuration.storageConfig import StorageConfig
from domain.configuration.diagnosticsConfig import DiagnosticsConfig
from domain.models.stintSource import StintSource

# Infrastructure
from infrastructure.steps.Ingestion.readRaw import ReadRaw

class TestReadRaw(unittest.TestCase):
  """Verifies decoded collections and source values."""

  #
  def test_batches(self) -> None:
    """Preserves sample order and all slots."""

    #
    with TemporaryDirectory() as directory:
      path    = Path(directory)
      payload = bytearray(20700)
      struct.pack_into(
        "<I",
        payload,
        0,
        14
      )
      struct.pack_into(
        "<f",
        payload,
        6848,
        35.5
      )
      (path / "010.bin").write_bytes(payload)
      (path / "002.bin").write_bytes(payload)
      #
      reader = ReadRaw(
        StorageConfig(directory, 1),
        DiagnosticsConfig(
          "Bono",
          "%s start",
          "%s failed",
          "%s end | Elapsed: %.3f s",
          "Verified newly inserted samples: %d",
          "Bono execution failed",
          "Bono started",
          "Bono stopped",
          "Stint %s started",
          "Stint %s finished",
          "PersistRaw batch start | Stint: %s | Samples: %d",
          "PersistRaw batch end | Stint: %s | Inserted: %d | Elapsed: %.3f s",
          "ReadRaw batch start | Stint: %s",
          "ReadRaw batch end | Stint: %s | Samples: %d | Elapsed: %.3f s",
          "ReadRaw failed | Stint: %s",
          "PersistRaw batch failed | Stint: %s"
        )
      )
      batches = list(reader.Process((StintSource("01", path),)))
      self.assertEqual([batch.samples[0].sampleIndex for batch in batches], [2, 10])
      self.assertEqual(batches[0].samples[0].speed, 35.5)
      self.assertEqual(len(batches[0].wheels), 4)
      self.assertEqual(len(batches[0].participants), 64)
