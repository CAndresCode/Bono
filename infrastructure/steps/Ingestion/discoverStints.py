#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Discovers numbered Nexus stint directories without modifying them.
#=======================================================================================================================
from pathlib import Path

from domain.configuration.storageConfig import StorageConfig
from domain.models.stintSource import StintSource


class DiscoverStints:
  """Discovers candidate stint directories, without inferring completion."""

  #
  def __init__(self, config: StorageConfig) -> None:
    """Initializes the source location."""
    self.path = Path(config.rawDataPath)

  #
  def Process(self) -> tuple[StintSource, ...]:
    """Returns numbered directories in numerical order.

    Returns:
      Discovered stint candidates, including potentially active stints.

    Raises:
      OSError: If the source cannot be accessed.
    """
    directories = (
      entry for entry in self.path.iterdir()
      if entry.is_dir() and entry.name.isascii() and entry.name.isdecimal()
    )
    return tuple(StintSource(entry.name, entry) for entry in sorted(directories, key=lambda entry: (int(entry.name), entry.name)))
