#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Represents a discovered stint directory.
#=======================================================================================================================
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class StintSource:
  """Identifies a source stint without modifying it."""

  stintId:  str
  path:     Path
