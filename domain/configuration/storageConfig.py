#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines raw source and batch configuration.
#=======================================================================================================================
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class StorageConfig:
  """Defines the source location and ingestion limits."""

  rawDataPath:  str
  batchSize:    int

  #
  def __post_init__(self) -> None:
    """Validates the configured batch size.

    Raises:
      ValueError: If the configured batch size is not positive.
    """

    #
    if self.batchSize <= 0:
      raise ValueError("Batch size must be positive")
