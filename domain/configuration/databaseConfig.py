#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines SQL Server connection settings.
#=======================================================================================================================
from dataclasses import dataclass

# Domain
from domain.enums.databaseAuthentication import DatabaseAuthentication


@dataclass(frozen=True, slots=True)
class DatabaseConfig:
  """Defines a Windows-authenticated SQL Server destination."""

  server:                  str
  database:                str
  timeoutSeconds:          int
  driver:                  str
  encrypt:                 bool
  trustServerCertificate:  bool
  scriptsPath:             str
  authentication:          DatabaseAuthentication
