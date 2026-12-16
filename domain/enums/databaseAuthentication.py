#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Identifies supported database authentication modes.
#=======================================================================================================================
from enum import Enum


class DatabaseAuthentication(Enum):
  """Identifies database authentication modes."""

  windows  = "windows"
