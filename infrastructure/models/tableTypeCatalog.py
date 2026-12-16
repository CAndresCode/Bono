#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Centralizes the physical definitions of database table types.
#=======================================================================================================================
from typing import Final

from domain.models.rawSample import RawSample
from domain.models.rawWheel import RawWheel
from domain.models.rawParticipant import RawParticipant
from domain.models.rawValueException import RawValueException
from infrastructure.enums.tableType import TableType
from infrastructure.models.tableTypeDefinition import TableTypeDefinition


class TableTypeCatalog:
  """Provides immutable definitions for the persistence contract."""

  rawSample:          Final[TableTypeDefinition[RawSample]]          = TableTypeDefinition(TableType.rawSample, "dbo", "RawSampleV14Collection", RawSample)
  rawWheel:           Final[TableTypeDefinition[RawWheel]]           = TableTypeDefinition(TableType.rawWheel, "dbo", "RawWheelCollection", RawWheel)
  rawParticipant:     Final[TableTypeDefinition[RawParticipant]]     = TableTypeDefinition(TableType.rawParticipant, "dbo", "RawParticipantCollection", RawParticipant)
  rawValueException:  Final[TableTypeDefinition[RawValueException]]  = TableTypeDefinition(TableType.rawValueException, "dbo", "RawValueExceptionCollection", RawValueException)
