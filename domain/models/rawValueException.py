#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Preserves otherwise unrepresentable source field bits.
#=======================================================================================================================
from dataclasses import dataclass
from typing import ClassVar

# Domain
from domain.enums.recordScope import RecordScope


@dataclass(frozen=True, slots=True)
class RawValueException:
  """Preserves exceptional source values."""

  sampleSlot: ClassVar[int] = 0

  sampleIndex:  int
  scope:        RecordScope
  slotIndex:    int
  fieldName:    str
  rawBits:      bytes
