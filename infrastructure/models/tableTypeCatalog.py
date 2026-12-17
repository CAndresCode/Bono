#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Centralizes the physical definitions of database table types.
#=======================================================================================================================
from typing import Final

# Domain
from domain.models.rawSample import RawSample
from domain.models.rawWheel import RawWheel
from domain.models.rawParticipant import RawParticipant
from domain.models.rawValueException import RawValueException

# Infrastructure
from infrastructure.enums.tableType import TableType
from infrastructure.models.tableTypeDefinition import TableTypeDefinition

class TableTypeCatalog:
  """Provides immutable definitions for the persistence contract."""

  schema: Final[str] = "dbo"

  #
  rawSample:          Final[TableTypeDefinition[RawSample]]          = TableTypeDefinition(
    TableType.rawSample,
    schema,
    "RawSampleV14Collection",
    RawSample
  )

  #
  rawWheel:           Final[TableTypeDefinition[RawWheel]]           = TableTypeDefinition(
    TableType.rawWheel,
    schema,
    "RawWheelCollection",
    RawWheel
  )

  #
  rawParticipant:     Final[TableTypeDefinition[RawParticipant]]     = TableTypeDefinition(
    TableType.rawParticipant,
    schema,
    "RawParticipantCollection",
    RawParticipant
  )

  #
  rawValueException:  Final[TableTypeDefinition[RawValueException]]  = TableTypeDefinition(
    TableType.rawValueException,
    schema,
    "RawValueExceptionCollection",
    RawValueException
  )

  #
  @classmethod
  def Contains(cls, definition: TableTypeDefinition[object]) -> bool:
    """Checks whether the supplied definition is registered.

    Args:
      definition (TableTypeDefinition[object]): Definition to validate.

    Returns:
      bool: Whether the catalog contains an equivalent definition.
    """

    #
    for candidate in vars(cls).values():

      #
      if isinstance(candidate, TableTypeDefinition) and candidate == definition:
        return True

    return False
