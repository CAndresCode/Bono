#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Constructs and executes the ordered ingestion pipeline steps.
#=======================================================================================================================
import logging
from time import perf_counter

# Domain
from domain.configuration.appConfig import AppConfig

# Application
from application.abc.baseIngestionStep import BaseIngestionStep

# Infrastructure
from infrastructure.steps.Ingestion.discoverStints import DiscoverStints
from infrastructure.steps.Ingestion.readRaw import ReadRaw
from infrastructure.steps.Ingestion.persistRaw import PersistRaw


class IngestionPipeline:
  """Coordinates the ordered ingestion steps."""

  #
  def __init__(self, config: AppConfig) -> None:
    """Initializes the pipeline and its processing steps.

    Args:
      config (AppConfig): Root application configuration.
    """
    self.diagnostics  = config.diagnostics
    self.logger       = logging.getLogger(self.diagnostics.loggerName)

    #
    self.steps: list[BaseIngestionStep] = [
      DiscoverStints(config.storage),
      ReadRaw(config.storage, config.diagnostics),
      PersistRaw(config.database, config.diagnostics)
    ]

  #
  def Execute(self) -> object:
    """Executes steps sequentially and returns the final result.

    Returns:
      object: Output of the last executed step, or None if processing stops.
    """

    #
    result: object = None
    for step in self.steps:

      #
      result = self.ExecuteStep(step, result)
      if result is None:
        break

    return result

  #
  def ExecuteStep(self, step: BaseIngestionStep, data: object) -> object:
    """Executes a step and records its duration.

    Args:
      step (BaseIngestionStep): Processing step to execute.
      data (object): Output of the preceding step.

    Returns:
      object: Output of the current step.
    """
    stepName = type(step).__name__
    self.logger.debug(self.diagnostics.stepStart, stepName)

    #
    start = perf_counter()
    try:
      result = step.Process(data)
    except Exception:
      self.logger.exception(self.diagnostics.stepFailure, stepName)
      raise

    self.logger.debug(self.diagnostics.stepEnd, stepName, perf_counter() - start)
    return result
