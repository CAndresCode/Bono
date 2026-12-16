#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Identifies supported database table types.
#=======================================================================================================================
from enum import Enum, auto


class TableType(Enum):
  """Identifies supported database table types."""

  rawSample          = auto()
  rawWheel           = auto()
  rawParticipant     = auto()
  rawValueException  = auto()
