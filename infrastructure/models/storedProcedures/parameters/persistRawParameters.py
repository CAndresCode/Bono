#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines the binary persistence procedure arguments.
#=======================================================================================================================
from dataclasses import dataclass

# Domain
from domain.models.rawSample import RawSample

# Infrastructure
from infrastructure.models.tableTypes.tableParameter import TableParameter


@dataclass(frozen=True, slots=True)
class PersistRawParameters:
  """Defines the single collection of original binary files."""

  samples: TableParameter[RawSample]
