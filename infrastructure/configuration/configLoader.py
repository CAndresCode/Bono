#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Loads Bono configuration and initializes logging.
#=======================================================================================================================
import json
from pathlib import Path

# Domain
from domain.configuration.appConfig import AppConfig
from domain.configuration.databaseConfig import DatabaseConfig
from domain.configuration.diagnosticsConfig import DiagnosticsConfig
from domain.enums.databaseAuthentication import DatabaseAuthentication
from domain.configuration.storageConfig import StorageConfig

class ConfigLoader:
  """Loads application settings from the configured JSON file."""

  #
  def Load(self, path: Path) -> dict[str, object]:
    """Loads the native JSON configuration.

    Args:
      path (Path): Application configuration file.

    Returns:
      dict[str, object]: Native configuration values.

    Raises:
      OSError: If the configuration file cannot be read.
      ValueError: If the configuration or logging settings are invalid.
    """

    #
    with path.open(encoding="utf-8") as file:
      return json.load(file)

  #
  def Parse(self, config: dict[str, object], path: Path) -> AppConfig:
    """Builds validated application settings from the native configuration.

    Args:
      config (dict[str, object]): Native configuration values.
      path (Path): Application configuration file.

    Returns:
      AppConfig: Validated application settings.
    """
    databaseSettings = config["database"]
    databaseSettings["scriptsPath"] = str((path.resolve().parent / databaseSettings["scriptsPath"]).resolve())
    databaseSettings["authentication"] = DatabaseAuthentication(databaseSettings["authentication"])
    #
    applicationConfig = AppConfig(
      StorageConfig(**config["storage"]),
      DatabaseConfig(**databaseSettings),
      DiagnosticsConfig(**config["diagnostics"])
    )
    return applicationConfig
