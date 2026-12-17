#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Groups decoded source samples for transactional persistence.
#=======================================================================================================================
from dataclasses import dataclass

# Domain
from domain.models.rawSample import RawSample
from domain.models.rawWheel import RawWheel
from domain.models.rawParticipant import RawParticipant
from domain.models.rawValueException import RawValueException
from domain.models.stintSource import StintSource


@dataclass(frozen=True, slots=True)
class RawBatch:
  """Groups all related rows from one stint."""

  source:        StintSource
  samples:       tuple[RawSample, ...]
  wheels:        tuple[RawWheel, ...]
  participants:  tuple[RawParticipant, ...]
  exceptions:    tuple[RawValueException, ...]
