#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Consumes raw batches and persists them through SQL Server procedures.
#=======================================================================================================================
import logging
from collections.abc import Iterator
from pathlib import Path

from application.abc.baseIngestionStep import BaseIngestionStep
from domain.configuration.databaseConfig import DatabaseConfig
from domain.models.rawSample import RawSample
from infrastructure.services.sqlServer import SqlServer


class PersistRaw(BaseIngestionStep):
  """Persists bounded raw sample batches through SQL execution scripts."""

  #
  def __init__(self, config: DatabaseConfig) -> None:
    """Initializes the database service and execution script location."""
    self.sqlServer   = SqlServer(config)
    self.scriptsPath = Path(__file__).resolve().parents[3] / "sql" / "execution"
    self.logger      = logging.getLogger("Bono")

  #
  def Process(self, data: object) -> int:
    """Consumes batches and returns the number of newly inserted samples."""

    #
    if not isinstance(data, Iterator):
      raise TypeError("Expected an iterator of raw batches")

    #
    inserted = 0
    try:

      #
      for batch in data:

        #
        if not isinstance(batch, tuple) or not all(isinstance(sample, RawSample) for sample in batch):
          raise TypeError("Expected a tuple of raw samples")

        #
        if not batch:
          continue

        self.sqlServer.Connect()
        inserted += self.Persist(batch)
    finally:
      self.sqlServer.Disconnect()

    self.logger.info("New raw samples: %d", inserted)
    return inserted

  #
  def Persist(self, batch: tuple[RawSample, ...]) -> int:
    """Persists one batch atomically, preserving the binary payload."""

    #
    try:
      self.sqlServer.Execute(self.scriptsPath / "prepareRawBatch.sql")
      self.sqlServer.ExecuteMany(
        self.scriptsPath / "stageRawSample.sql",
        [(sample.stintPath, sample.sampleIndex, sample.stintId, sample.fileName, sample.payload) for sample in batch]
      )
      rows = self.sqlServer.Execute(self.scriptsPath / "persistRaw.sql")

      #
      if len(rows) != 1 or len(rows[0]) != 1:
        raise ValueError("Unexpected SQL Server result")

      #
      inserted = int(rows[0][0])
      if not 0 <= inserted <= len(batch):
        raise ValueError("Unexpected SQL Server insertion count")

      self.sqlServer.Commit()
      return inserted
    except Exception:
      self.sqlServer.Rollback()
      raise
