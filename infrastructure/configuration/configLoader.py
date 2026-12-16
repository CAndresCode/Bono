#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Loads Bono configuration and initializes logging.
#=======================================================================================================================
import json
import logging.config
from pathlib import Path

from domain.configuration.storageConfig import StorageConfig


class ConfigLoader:
  """Loads application settings from the configured JSON file."""

  #
  def Load(self, path: Path) -> StorageConfig:
    """Loads storage settings and configures logging.

    Args:
      path: Application configuration file.

    Returns:
      Storage settings.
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
    return StorageConfig(**config["storage"])
