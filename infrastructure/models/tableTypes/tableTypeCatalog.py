#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Centralizes the physical definitions of database table types.
#=======================================================================================================================
from typing import Final

# Domain
from domain.models.rawSample import RawSample

# Infrastructure
from infrastructure.enums.tableType import TableType
from infrastructure.models.tableTypes.tableTypeDefinition import TableTypeDefinition

class TableTypeCatalog:
  """Provides immutable definitions for the persistence contract."""

  schema: Final[str] = "dbo"

  #
  rawSample: Final[TableTypeDefinition[RawSample]] = TableTypeDefinition(
    TableType.rawSample,
    schema,
    "TT_ING_MV_RawSamples",
    RawSample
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
