#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines the root Bono application configuration.
#=======================================================================================================================
from dataclasses import dataclass

# Domain
from domain.configuration.databaseConfig import DatabaseConfig
from domain.configuration.diagnosticsConfig import DiagnosticsConfig
from domain.configuration.storageConfig import StorageConfig


@dataclass(frozen=True, slots=True)
class AppConfig:
  """Groups storage and database settings."""

  storage:      StorageConfig
  database:     DatabaseConfig
  diagnostics:  DiagnosticsConfig
