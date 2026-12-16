#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines SQL Server connection settings.
#=======================================================================================================================
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DatabaseConfig:
  """Defines a Windows-authenticated SQL Server destination."""

  server:          str
  database:        str
  timeoutSeconds:  int
