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
    """Initializes the reusable database service.

    Args:
      config (DatabaseConfig): Database connection settings.
    """
    self.databaseService   = DatabaseService(config)
    self.scriptsPath = Path(__file__).resolve().parents[3] / "sql" / "execution"
    self.logger      = logging.getLogger("Bono")

  #
  def Process(self, data: object) -> int:
    """Persists and verifies each batch in one transaction.

    Args:
      data (object): Iterator of decoded raw batches.

    Returns:
      int: Number of newly inserted samples.

    Raises:
      TypeError: If the input is not a raw batch iterator.
    """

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
    """Passes typed collections and commits only after SQL verification.

    Args:
      batch (RawBatch): Decoded sample, wheel, participant and exception collections.

    Returns:
      int: Number of newly inserted samples.

    Raises:
      ValueError: If the stored procedure returns an invalid verification result.
    """

    samples      = ["RawSampleV14Collection", "dbo", *(astuple(row) for row in batch.samples)]
    wheels       = ["RawWheelCollection", "dbo", *(astuple(row) for row in batch.wheels)]
    participants = ["RawParticipantCollection", "dbo", *(astuple(row) for row in batch.participants)]
    exceptions   = ["RawValueExceptionCollection", "dbo", *(astuple(row) for row in batch.exceptions)]

    #
    def ValidateResult(rows: tuple[tuple[object, ...], ...]) -> None:
      """Validates the stored procedure result before committing.

      Args:
        rows (tuple[tuple[object, ...], ...]): Stored procedure result rows.

      Raises:
        ValueError: If the result does not confirm the full batch.
      """

      #
      if len(rows) != 1 or len(rows[0]) != 2:
        raise ValueError("Unexpected SQL verification result")

      #
      inserted, verified = map(int, rows[0])
      if not 0 <= inserted <= len(batch.samples) or verified != len(batch.samples):
        raise ValueError("SQL verification failed")

    rows = self.databaseService.Execute(self.scriptsPath / "persistRaw.sql", (
      batch.source.stintId, str(batch.source.path.resolve()), samples, wheels, participants, exceptions
    ), validateResult=ValidateResult)

    return int(rows[0][0])
