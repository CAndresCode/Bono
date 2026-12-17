#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines supported scalar and table parameter types.
#=======================================================================================================================
# Infrastructure
from infrastructure.models.tableTypes.tableParameter import TableParameter

type DatabaseScalar = str | bytes | bool | int | float | None
type DatabaseParameter = DatabaseScalar | TableParameter[object]
type DriverParameter = DatabaseScalar | list[str | tuple[object, ...]]
type DatabaseRows = tuple[tuple[object, ...], ...]
