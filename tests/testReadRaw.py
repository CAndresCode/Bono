#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Tests bounded binary reads and integrity checks.
#=======================================================================================================================
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from domain.configuration.storageConfig import StorageConfig
from domain.models.stintSource import StintSource
from infrastructure.steps.Ingestion.readRaw import ReadRaw


class TestReadRaw(unittest.TestCase):
  """Tests original byte preservation."""

  #
  def test_batches(self) -> None:
    """Preserves bytes and numeric order in bounded batches."""

    #
    with TemporaryDirectory() as directory:
      path = Path(directory)
      (path / "010.bin").write_bytes(b"abc")
      (path / "002.bin").write_bytes(b"\x00\xff\x01")
      (path / "setup.json").write_text("{}")
      reader  = ReadRaw(StorageConfig(directory, 1, 3))
      batches = list(reader.Process((StintSource("01", path),)))
      self.assertEqual([batch[0].sampleIndex for batch in batches], [2, 10])
      self.assertEqual(batches[0][0].payload, b"\x00\xff\x01")
      self.assertEqual(batches[1][0].payload, b"abc")

  #
  def test_incomplete(self) -> None:
    """Rejects a file that does not match the configured sample size."""

    #
    with TemporaryDirectory() as directory:
      path = Path(directory)
      (path / "001.bin").write_bytes(b"x")
      reader = ReadRaw(StorageConfig(directory, 1, 3))

      #
      with self.assertRaises(ValueError):
        list(reader.Process((StintSource("01", path),)))
