#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines the common contract for sequential ingestion steps.
#=======================================================================================================================
from abc import ABC, abstractmethod


class BaseIngestionStep(ABC):
  """Defines a processing stage within the ingestion pipeline."""

  #
  @abstractmethod
  def Process(self, data: object) -> object:
    """Processes the preceding step output.

    Args:
      data (object): Output of the preceding step, or None for the first step.

    Returns:
      object: Output for the next step, or None to stop processing.
    """
    pass
