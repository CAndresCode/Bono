#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Persists decoded batches through a single SQL Server stored procedure.
#=======================================================================================================================
import logging
from pathlib import Path
from collections.abc import Iterator
from dataclasses import astuple

from application.abc.baseIngestionStep import BaseIngestionStep
from domain.configuration.databaseConfig import DatabaseConfig
from domain.models.rawBatch import RawBatch
from infrastructure.services.databaseService import DatabaseService


class PersistRaw(BaseIngestionStep):
  """Passes complete collections to SQL Server."""

  #
  def __init__(self, config: DatabaseConfig) -> None:
    """Initializes the reusable SQL service."""
    self.databaseService   = DatabaseService(config)
    self.scriptsPath = Path(__file__).resolve().parents[3] / "sql" / "execution"
    self.logger      = logging.getLogger("Bono")

  #
  def Process(self, data: object) -> int:
    """Persists and verifies each batch in one transaction."""

    #
    if not isinstance(data, Iterator):
      raise TypeError("Expected raw batch iterator")

    #
    inserted = 0
    try:

      #
      for batch in data:

        #
        if not isinstance(batch, RawBatch):
          raise TypeError("Expected RawBatch")

        self.databaseService.Connect()
        inserted += self.Persist(batch)
    finally:
      self.databaseService.Disconnect()

    self.logger.info("Verified newly inserted samples: %d", inserted)
    return inserted

  #
  def Persist(self, batch: RawBatch) -> int:
    """Passes typed collections and commits only after SQL verification."""

    #
    try:
      samples      = ["RawSampleV14Collection", "dbo", *(astuple(row) for row in batch.samples)]
      wheels       = ["RawWheelCollection", "dbo", *(astuple(row) for row in batch.wheels)]
      participants = ["RawParticipantCollection", "dbo", *(astuple(row) for row in batch.participants)]
      exceptions   = ["RawValueExceptionCollection", "dbo", *(astuple(row) for row in batch.exceptions)]
      rows         = self.databaseService.Execute(self.scriptsPath / "persistRaw.sql", (
        batch.source.stintId, str(batch.source.path.resolve()), samples, wheels, participants, exceptions
      ))

      #
      if len(rows) != 1 or len(rows[0]) != 2:
        raise ValueError("Unexpected SQL verification result")

      #
      inserted, verified = map(int, rows[0])
      if not 0 <= inserted <= len(batch.samples) or verified != len(batch.samples):
        raise ValueError("SQL verification failed")

      self.databaseService.Commit()
      return inserted
    except Exception:
      self.databaseService.Rollback()
      raise
