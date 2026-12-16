#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Consumes raw batches and persists them without transformation.
#=======================================================================================================================
import logging
from collections.abc import Iterator

from application.abc.baseIngestionStep import BaseIngestionStep
from domain.configuration.databaseConfig import DatabaseConfig
from domain.models.rawSample import RawSample
from infrastructure.services.sqlServerStorage import SqlServerStorage


class PersistRaw(BaseIngestionStep):
  """Persists bounded raw sample batches."""

  #
  def __init__(self, config: DatabaseConfig) -> None:
    """Initializes the SQL Server storage adapter."""
    self.storage  = SqlServerStorage(config)
    self.logger   = logging.getLogger("Bono")

  #
  def Process(self, data: object) -> int:
    """Consumes batches and returns the number of inserted samples."""

    #
    if not isinstance(data, Iterator):
      raise TypeError("Expected an iterator of raw batches")

    #
    inserted = 0
    for batch in data:

      #
      if not isinstance(batch, tuple) or not all(isinstance(sample, RawSample) for sample in batch):
        raise TypeError("Expected a tuple of raw samples")

      inserted += self.storage.Persist(batch)

    self.logger.info("New raw samples: %d", inserted)
    return inserted
