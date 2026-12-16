#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines the raw source storage configuration.
#=======================================================================================================================
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class StorageConfig:
  """Defines the location of Nexus raw files."""

  rawDataPath:  str
