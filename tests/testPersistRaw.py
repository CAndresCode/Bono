#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Tests the relational persistence contract.
#=======================================================================================================================
import struct
import unittest
from pathlib import Path
from unittest.mock import Mock

# Domain
from domain.configuration.databaseConfig import DatabaseConfig
from domain.configuration.diagnosticsConfig import DiagnosticsConfig
from domain.enums.databaseAuthentication import DatabaseAuthentication
from domain.models.rawBatch import RawBatch
from domain.models.stintSource import StintSource

# Infrastructure
from infrastructure.enums.storedProcedure import StoredProcedure
from infrastructure.models.tableParameter import TableParameter
from infrastructure.models.persistRawParameters import PersistRawParameters
from infrastructure.models.tableTypeCatalog import TableTypeCatalog
from infrastructure.services.ams2Decoder import Ams2Decoder
from infrastructure.steps.Ingestion.persistRaw import PersistRaw

class TestPersistRaw(unittest.TestCase):
  """Verifies TVP calls and transaction checks."""

  #
  def test_batch(self) -> None:
    """Commits only after the expected verified count."""
    payload = bytearray(20700)
    struct.pack_into(
      "<I",
      payload,
      0,
      14
    )
    sample, wheels, participants, exceptions = Ams2Decoder().Decode(bytes(payload), 1, "001.bin")

    #
    batch = RawBatch(
      StintSource("01", Path("01")),
      (sample,),
      wheels,
      participants,
      exceptions
    )

    #
    step  = PersistRaw(
      DatabaseConfig(
        ".",
        "Bono",
        120,
        "ODBC Driver 18 for SQL Server",
        True,
        False,
        "",
        DatabaseAuthentication.windows
      ),
      DiagnosticsConfig(
        "Bono",
        "%s start",
        "%s failed",
        "%s end | Elapsed: %.3f s",
        "Verified: %d",
        "Failed",
        "Bono started",
        "Bono stopped",
        "Stint %s started",
        "Stint %s finished",
        "PersistRaw batch start | Stint: %s | Samples: %d",
        "PersistRaw batch end | Stint: %s | Inserted: %d | Elapsed: %.3f s",
        "ReadRaw batch start | Stint: %s",
        "ReadRaw batch end | Stint: %s | Samples: %d | Elapsed: %.3f s",
        "ReadRaw failed | Stint: %s",
        "PersistRaw batch failed | Stint: %s"
      )
    )
    step.databaseService = Mock()
    #
    def Execute(
      procedure:  StoredProcedure,
      parameters: PersistRawParameters,
      validateResult
    ) -> tuple[tuple[int, int], ...]:
      """Simulates the service's pre-commit result validation."""
      rows = ((1, 1),)
      validateResult(rows)
      return rows

    step.databaseService.Execute.side_effect = Execute
    self.assertEqual(step.Process(iter([batch])), 1)
    step.databaseService.Execute.assert_called_once()
    self.assertIs(step.databaseService.Execute.call_args.args[0], StoredProcedure.persistRaw)
    parameters = step.databaseService.Execute.call_args.args[1]
    self.assertEqual(parameters.samples, TableParameter(TableTypeCatalog.rawSample, batch.samples))
    self.assertEqual(parameters.wheels, TableParameter(TableTypeCatalog.rawWheel, batch.wheels))
    self.assertEqual(parameters.participants, TableParameter(TableTypeCatalog.rawParticipant, batch.participants))
    self.assertEqual(parameters.exceptions, TableParameter(TableTypeCatalog.rawValueException, batch.exceptions))
    step.databaseService.Commit.assert_not_called()
    step.databaseService.Disconnect.assert_called_once()

    step.databaseService.reset_mock()
    #
    def ExecuteInvalid(
      procedure:  StoredProcedure,
      parameters: PersistRawParameters,
      validateResult
    ) -> tuple[tuple[int, int], ...]:
      """Simulates a rejected pre-commit result."""
      rows = ((1, 0),)
      validateResult(rows)
      return rows

    step.databaseService.Execute.side_effect = ExecuteInvalid

    #
    with self.assertRaises(ValueError):
      step.Process(iter([batch]))

    step.databaseService.Rollback.assert_not_called()
    step.databaseService.Commit.assert_not_called()
