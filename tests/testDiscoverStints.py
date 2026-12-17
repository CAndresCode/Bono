#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Verifies numbered stint discovery and missing source handling.
#=======================================================================================================================
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

# Domain
from domain.configuration.storageConfig import StorageConfig

# Infrastructure
from infrastructure.steps.Ingestion.discoverStints import DiscoverStints

class TestDiscoverStints(unittest.TestCase):
  """Tests source discovery without modifying Nexus data."""

  #
  def test_numeric_order(self) -> None:
    """Discovers only numbered folders in numeric order."""

    #
    with TemporaryDirectory() as directory:
      root = Path(directory)

      #
      for name in ("100", "02", "01", "Setup"):
        (root / name).mkdir()

      (root / "003").touch()
      result = DiscoverStints(StorageConfig(directory, 500)).Process(None)
      self.assertEqual([entry.stintId for entry in result], ["01", "02", "100"])

  #
  def test_missing_root(self) -> None:
    """Reports missing source directories."""

    #
    with TemporaryDirectory() as directory:
      discovery = DiscoverStints(StorageConfig(str(Path(directory) / "missing"), 500))

      #
      with self.assertRaises(FileNotFoundError):
        discovery.Process(None)
