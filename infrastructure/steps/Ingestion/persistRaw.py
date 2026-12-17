#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Persists decoded batches through a single SQL Server stored procedure.
#=======================================================================================================================
import logging
from time import perf_counter
from collections.abc import Iterator

# Domain
from domain.configuration.databaseConfig import DatabaseConfig
from domain.configuration.diagnosticsConfig import DiagnosticsConfig
from domain.models.rawBatch import RawBatch

# Application
from application.abc.baseIngestionStep import BaseIngestionStep

# Infrastructure
from infrastructure.enums.storedProcedure import StoredProcedure
from infrastructure.services.databaseService import DatabaseService
from infrastructure.models.tableParameter import TableParameter
from infrastructure.models.tableTypeCatalog import TableTypeCatalog
from infrastructure.models.persistRawParameters import PersistRawParameters
from infrastructure.models.persistRawResult import PersistRawResult
from infrastructure.models.databaseParameterTypes import DatabaseRows

class PersistRaw(BaseIngestionStep):
  """Passes complete collections to SQL Server."""

  #
  def __init__(self, config: DatabaseConfig, diagnostics: DiagnosticsConfig) -> None:
    """Initializes the reusable database service.

    Args:
      config (DatabaseConfig): Database connection settings.
      diagnostics (DiagnosticsConfig): Application diagnostics settings.
    """
    self.databaseService  = DatabaseService(config)
    self.diagnostics      = diagnostics
    self.logger           = logging.getLogger(diagnostics.loggerName)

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

        #
        start = perf_counter()
        self.logger.debug(self.diagnostics.batchStart, batch.source.stintId, len(batch.samples))
        try:
          self.databaseService.Connect()
          count = self.Persist(batch)
        except Exception:
          self.logger.exception(self.diagnostics.batchFailure, batch.source.stintId)
          raise

        inserted += count
        self.logger.debug(
          self.diagnostics.batchEnd,
          batch.source.stintId,
          count,
          perf_counter() - start
        )
    finally:
      self.databaseService.Disconnect()

    self.logger.info(self.diagnostics.persisted, inserted)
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

    #
    parameters = PersistRawParameters(
      sourceStintId = batch.source.stintId,
      sourcePath    = str(batch.source.path.resolve()),
      samples       = TableParameter(TableTypeCatalog.rawSample, batch.samples),
      wheels        = TableParameter(TableTypeCatalog.rawWheel, batch.wheels),
      participants  = TableParameter(TableTypeCatalog.rawParticipant, batch.participants),
      exceptions    = TableParameter(TableTypeCatalog.rawValueException, batch.exceptions)
    )

    #
    def ValidateResult(rows: DatabaseRows) -> None:
      """Validates the stored procedure result before committing.

      Args:
        rows (DatabaseRows): Stored procedure result rows.

      Raises:
        ValueError: If the result does not confirm the full batch.
      """
      result = self.ParseResult(rows)

      #
      if not 0 <= result.insertedCount <= len(batch.samples) or result.verifiedCount != len(batch.samples):
        raise ValueError("SQL verification failed")

    rows = self.databaseService.Execute(StoredProcedure.persistRaw, parameters, validateResult=ValidateResult)
    return self.ParseResult(rows).insertedCount

  #
  def ParseResult(self, rows: DatabaseRows) -> PersistRawResult:
    """Converts the database result into a typed persistence result.

    Args:
      rows (DatabaseRows): Result rows from the database boundary.

    Returns:
      PersistRawResult: Named persistence counts.

    Raises:
      ValueError: If the returned result does not match its contract.
    """

    #
    match rows:
      case ((int(insertedCount), int(verifiedCount)),):
        return PersistRawResult(insertedCount, verifiedCount)
      case _:
        raise ValueError("Unexpected SQL verification result")
