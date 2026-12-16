#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Preserves otherwise unrepresentable source field bits.
#=======================================================================================================================
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RawValueException:
  """Preserves exceptional source values."""

  sampleIndex:  int
  scope:        int
  slotIndex:    int
  fieldName:    str
  rawBits:      bytes
