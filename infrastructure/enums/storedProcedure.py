#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Identifies the supported stored procedure execution scripts.
#=======================================================================================================================
from enum import Enum


class StoredProcedure(Enum):
  """Defines the registered stored procedure execution scripts."""

  persistRaw = "SPB_ING_MV_RawSamples.sql"
