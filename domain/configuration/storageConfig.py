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
  batchSize:    int = 500
  sampleSize:   int = 20700

  #
  def __post_init__(self) -> None:
    """Validates the configured batch and sample sizes.

    Raises:
      ValueError: If the configured batch or sample size is not positive.
    """

    #
    if self.batchSize <= 0 or self.sampleSize <= 0:
      raise ValueError("Batch and sample sizes must be positive")
