#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Starts Bono and executes its ingestion pipeline.
#=======================================================================================================================
import logging
from pathlib import Path
from typing import Final

# Infrastructure
from infrastructure.enums.exitCode import ExitCode
from infrastructure.configuration.configLoader import ConfigLoader
from infrastructure.logging.loggingLifecycle import LoggingLifecycle

#
def ExecuteBono() -> ExitCode:
  """Executes raw ingestion.

  Returns:
    ExitCode: Application execution status.
  """

  #
  try:
    configName: Final[str] = "app.config.json"
    configPath = Path(__file__).resolve().parent / configName
    loader     = ConfigLoader()
    settings   = loader.Load(configPath)
    loggingConfig = settings["logging"]

    #
    with LoggingLifecycle(loggingConfig):
      logger = logging.getLogger()

      #
      try:
        config = loader.Parse(settings, configPath)
      except Exception:
        logger.exception("Unable to initialize application configuration")
        return ExitCode.failure

      logger = logging.getLogger(config.diagnostics.loggerName)
      logger.info(config.diagnostics.started)

      #
      try:
        # Application
        from application.pipelines.ingestionPipeline import IngestionPipeline

        IngestionPipeline(config).Execute()
      except BaseException:
        logger.exception(config.diagnostics.executionFailure)
        return ExitCode.failure
      finally:
        logger.info(config.diagnostics.stopped)

    return ExitCode.success
  except Exception:
    logging.exception("Unable to initialize application configuration or logging")
    return ExitCode.failure


#
if __name__ == "__main__":
  raise SystemExit(ExecuteBono())
