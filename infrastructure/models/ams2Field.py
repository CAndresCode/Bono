#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines an audited binary field descriptor.
#=======================================================================================================================
from dataclasses import dataclass

# Infrastructure
from infrastructure.enums.binaryFieldType import BinaryFieldType

@dataclass(frozen=True, slots=True)
class Ams2Field:
  """Identifies a field within a Shared Memory V14 capture."""

  name:      str
  kind:      BinaryFieldType
  offset:    int
  byteSize:  int
  stride:    int
