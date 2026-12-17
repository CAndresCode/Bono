#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines the physical contract of a database table type.
#=======================================================================================================================
from dataclasses import dataclass

# Infrastructure
from infrastructure.enums.tableType import TableType

@dataclass(frozen=True, slots=True)
class TableTypeDefinition[T]:
  """Defines a database table type and its associated row model."""

  tableType:  TableType
  schema:     str
  name:       str
  rowType:    type[T]
