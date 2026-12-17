#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Verifies pipeline ownership and execution of ingestion steps.
#=======================================================================================================================
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

# Domain
from domain.configuration.storageConfig import StorageConfig
from domain.configuration.appConfig import AppConfig
from domain.configuration.databaseConfig import DatabaseConfig
from domain.configuration.diagnosticsConfig import DiagnosticsConfig
from domain.enums.databaseAuthentication import DatabaseAuthentication

# Application
from application.abc.baseIngestionStep import BaseIngestionStep
from application.pipelines.ingestionPipeline import IngestionPipeline

# Infrastructure
from infrastructure.steps.Ingestion.readRaw import ReadRaw
from infrastructure.steps.Ingestion.persistRaw import PersistRaw
from infrastructure.steps.Ingestion.discoverStints import DiscoverStints

class TestIngestionPipeline(unittest.TestCase):
  """Tests construction and sequential execution of ingestion steps."""

  #
  def test_discovery(self) -> None:
    """Constructs and executes the discovery step internally."""

    #
    with TemporaryDirectory() as directory:
      (Path(directory) / "01").mkdir()

      #
      pipeline = IngestionPipeline(
        AppConfig(
          StorageConfig(directory, 500),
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
      )
      self.assertEqual(len(pipeline.steps), 3)
      self.assertIsInstance(pipeline.steps[0], DiscoverStints)
      self.assertIsInstance(pipeline.steps[0], BaseIngestionStep)
      self.assertIsInstance(pipeline.steps[1], ReadRaw)
      self.assertIsInstance(pipeline.steps[2], PersistRaw)
      self.assertEqual(pipeline.steps[0].Process(None)[0].stintId, "01")

  #
  def test_sequential_execution(self) -> None:
    """Passes each step result to the next step."""

    #
    pipeline = IngestionPipeline(
      AppConfig(
        StorageConfig(".", 500),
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
    )
    first    = Mock(spec=BaseIngestionStep)
    second   = Mock(spec=BaseIngestionStep)
    first.Process.return_value  = ("sample",)
    second.Process.return_value = "done"
    pipeline.steps = [first, second]
    self.assertEqual(pipeline.Execute(), "done")
    first.Process.assert_called_once_with(None)
    second.Process.assert_called_once_with(("sample",))

  #
  def test_short_circuit(self) -> None:
    """Stops execution when a step returns None."""

    #
    pipeline = IngestionPipeline(
      AppConfig(
        StorageConfig(".", 500),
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
    )
    first    = Mock(spec=BaseIngestionStep)
    second   = Mock(spec=BaseIngestionStep)
    first.Process.return_value = None
    pipeline.steps = [first, second]
    self.assertIsNone(pipeline.Execute())
    second.Process.assert_not_called()
