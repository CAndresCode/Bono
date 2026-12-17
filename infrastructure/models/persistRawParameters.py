#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines the typed arguments of the raw persistence procedure.
#=======================================================================================================================
from dataclasses import dataclass

# Domain
from domain.models.rawSample import RawSample
from domain.models.rawWheel import RawWheel
from domain.models.rawParticipant import RawParticipant
from domain.models.rawValueException import RawValueException

# Infrastructure
from infrastructure.models.tableParameter import TableParameter

@dataclass(frozen=True, slots=True)
class PersistRawParameters:
  """Defines the stored procedure parameters in declaration order."""

  sourceStintId:  str
  sourcePath:     str
  samples:        TableParameter[RawSample]
  wheels:         TableParameter[RawWheel]
  participants:   TableParameter[RawParticipant]
  exceptions:     TableParameter[RawValueException]
