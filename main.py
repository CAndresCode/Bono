#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Starts Bono and executes its ingestion pipeline.
#=======================================================================================================================
import logging
from pathlib import Path
from typing import Final

# Application
from application.pipelines.ingestionPipeline import IngestionPipeline

# Infrastructure
from infrastructure.enums.exitCode import ExitCode
from infrastructure.configuration.configLoader import ConfigLoader

#
def ExecuteBono() -> ExitCode:
  """Executes raw ingestion.

  Returns:
    ExitCode: Application execution status.
  """

  #
  try:
    configName: Final[str] = "app.config.json"
    config = ConfigLoader().Load(Path(__file__).resolve().parent / configName)
  except Exception:
    logging.exception("Unable to initialize application configuration")
    return ExitCode.failure

  #
  try:
    IngestionPipeline(config).Execute()
  except Exception:
    logging.getLogger(config.diagnostics.loggerName).exception(config.diagnostics.executionFailure)
    return ExitCode.failure

  return ExitCode.success


#
if __name__ == "__main__":
  raise SystemExit(ExecuteBono())
