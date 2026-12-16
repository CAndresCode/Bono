#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines process exit codes.
#=======================================================================================================================
from enum import IntEnum


class ExitCode(IntEnum):
  """Defines the process exit status."""

  success  = 0
  failure  = 1
