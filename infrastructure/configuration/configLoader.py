#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Loads Bono configuration and initializes logging.
#=======================================================================================================================
import json
import logging.config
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
  def Load(self, path: Path) -> AppConfig:
    """Loads storage settings and configures logging.

    Args:
      path (Path): Application configuration file.

    Returns:
      AppConfig: Application settings.

    Raises:
      OSError: If the configuration file cannot be read.
      ValueError: If the configuration or logging settings are invalid.
    """

    #
    with path.open(encoding="utf-8") as file:
      config = json.load(file)

    #
    for handler in config["logging"]["handlers"].values():

      #
      if "filename" in handler:
        Path(handler["filename"]).parent.mkdir(parents=True, exist_ok=True)

    logging.config.dictConfig(config["logging"])
    databaseSettings = config["database"]
    databaseSettings["scriptsPath"] = str((path.resolve().parent / databaseSettings["scriptsPath"]).resolve())
    databaseSettings["authentication"] = DatabaseAuthentication(databaseSettings["authentication"])
    return AppConfig(
      StorageConfig(**config["storage"]),
      DatabaseConfig(**databaseSettings),
      DiagnosticsConfig(**config["diagnostics"])
    )
