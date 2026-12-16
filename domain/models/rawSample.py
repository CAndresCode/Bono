#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Represents an unchanged binary sample and its source identity.
#=======================================================================================================================
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RawSample:
  """Stores the original bytes and source identifiers."""

  stintId:      str
  stintPath:    str
  sampleIndex:  int
  fileName:     str
  payload:      bytes
