#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Groups original binary files for transactional persistence.
#=======================================================================================================================
from dataclasses import dataclass

# Domain
from domain.models.rawSample import RawSample
from domain.models.stintSource import StintSource


@dataclass(frozen=True, slots=True)
class RawBatch:
  """Groups complete source files from one stint."""

  source:   StintSource
  samples:  tuple[RawSample, ...]
