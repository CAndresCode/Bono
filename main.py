#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Starts Bono and executes its ingestion pipeline.
#=======================================================================================================================
import logging
from pathlib import Path

from application.pipelines.ingestionPipeline import IngestionPipeline
from infrastructure.configuration.configLoader import ConfigLoader
from infrastructure.steps.Ingestion.discoverStints import DiscoverStints


#
def ExecuteBono() -> int:
  """Executes read-only stint discovery and returns an exit code."""

  #
  try:
    config    = ConfigLoader().Load(Path(__file__).resolve().parent / "app.config.json")
    discovery = DiscoverStints(config)
    pipeline  = IngestionPipeline(discovery.Process)
    pipeline.Execute()
  except (OSError, ValueError, TypeError, KeyError):
    logging.getLogger("Bono").exception("Bono execution failed")
    return 1

  return 0


#
if __name__ == "__main__":
  raise SystemExit(ExecuteBono())
