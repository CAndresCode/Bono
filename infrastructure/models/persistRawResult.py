#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines the verified result of the raw persistence procedure.
#=======================================================================================================================
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class PersistRawResult:
  """Represents the inserted and verified sample counts."""

  insertedCount:  int
  verifiedCount:  int
