#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Identifies the persisted scope of an exceptional raw value.
#=======================================================================================================================
from enum import IntEnum


class RecordScope(IntEnum):
  """Preserves the database record scope codes."""

  sample       = 0
  wheel        = 1
  participant  = 2
