#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Identifies the primitive types in the AMS2 binary contract.
#=======================================================================================================================
from enum import Enum, auto


class BinaryFieldType(Enum):
  """Identifies supported binary field types."""

  character       = auto()
  floatingPoint   = auto()
  boolean         = auto()
  signedInteger   = auto()
  unsignedInteger = auto()
