#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Starts Bono and executes its ingestion pipeline.
#=======================================================================================================================
import logging
from pathlib import Path

from application.pipelines.ingestionPipeline import IngestionPipeline
from infrastructure.configuration.configLoader import ConfigLoader


#
def ExecuteBono() -> int:
  """Executes raw ingestion.

  Returns:
    int: Zero on success, or one if execution fails.
  """

  #
  try:
    config = ConfigLoader().Load(Path(__file__).resolve().parent / "app.config.json")
    IngestionPipeline(config).Execute()
  except Exception:
    logging.getLogger("Bono").exception("Bono execution failed")
    return 1

  return 0


#
if __name__ == "__main__":
  raise SystemExit(ExecuteBono())
