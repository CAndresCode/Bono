#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Orchestrates the initial read-only ingestion discovery stage.
#=======================================================================================================================
import logging
from collections.abc import Callable

from domain.models.stintSource import StintSource


class IngestionPipeline:
  """Coordinates discovery of candidate raw stints."""

  #
  def __init__(self, discoverStints: Callable[[], tuple[StintSource, ...]]) -> None:
    """Receives the configured discovery operation."""
    self.discoverStints  = discoverStints
    self.logger          = logging.getLogger("Bono")

  #
  def Execute(self) -> tuple[StintSource, ...]:
    """Discovers candidates without importing or modifying raw data."""
    self.logger.info("DiscoverStints start")
    stints = self.discoverStints()
    self.logger.info("DiscoverStints end | Candidates: %d", len(stints))
    return stints
