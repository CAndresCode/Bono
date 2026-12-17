#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Groups a table type definition and its strongly typed rows.
#=======================================================================================================================
from dataclasses import dataclass

# Infrastructure
from infrastructure.models.tableTypes.tableTypeDefinition import TableTypeDefinition

@dataclass(frozen=True, slots=True)
class TableParameter[T]:
  """Represents a typed table-valued parameter."""

  definition:  TableTypeDefinition[T]
  rows:        tuple[T, ...]

  #
  def __post_init__(self) -> None:
    """Validates that every row matches its table definition.

    Raises:
      TypeError: If a row does not match the declared row model.
    """

    #
    for row in self.rows:

      #
      if not isinstance(row, self.definition.rowType):
        raise TypeError("Table parameter row does not match its definition")
