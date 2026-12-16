#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines SQL Server connection settings.
#=======================================================================================================================
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DatabaseConfig:
  """Defines a Windows-authenticated SQL Server destination."""

  server:                  str
  database:                str
  timeoutSeconds:          int
  driver:                  str = "ODBC Driver 18 for SQL Server"
  encrypt:                 bool = True
  trustServerCertificate:  bool = False
  scriptsPath:             str = ""
