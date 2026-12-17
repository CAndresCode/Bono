#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-17
# Purpose: Manages synchronous and asynchronous logging lifecycle and drains pending records before shutdown.
#=======================================================================================================================
import logging
import logging.config
from copy import deepcopy
from logging.handlers import QueueHandler, QueueListener
from types import TracebackType
from typing import Self


class LoggingLifecycle:
  """Configures logging and manages the optional asynchronous listener."""

  #
  def __init__(self, config: dict[str, object]) -> None:
    """Stores the native logging configuration.

    Args:
      config (dict[str, object]): Configuration accepted by logging.config.dictConfig.
    """
    self.config                         = config
    self.listener: QueueListener | None = None

  #
  def __enter__(self) -> Self:
    """Configures logging and starts the listener when enabled.

    Returns:
      Self: Active logging lifecycle.

    Raises:
      RuntimeError: If the configured queue listener is missing.
      ValueError: If the logging mode is not a boolean.
    """

    #
    try:

      #
      config        = deepcopy(self.config)
      asyncEnabled  = config.pop("asyncEnabled")
      if type(asyncEnabled) is not bool:
        raise ValueError("asyncEnabled must be a boolean")

      #
      if not asyncEnabled:
        del config["handlers"]["queue"]
        config["root"]["handlers"]                = ["daily"]

        #
        for loggerConfig in config["loggers"].values():
          loggerConfig["handlers"] = ["daily"]
      logging.config.dictConfig(config)

      #
      if not asyncEnabled:
        return self

      #
      handler = logging.getHandlerByName("queue")
      if not isinstance(handler, QueueHandler) or handler.listener is None:
        raise RuntimeError("Logging queue listener is not configured")
      handler.listener.start()
      self.listener = handler.listener
      return self
    except BaseException:
      logging.shutdown()
      raise

  #
  def __exit__(
    self,
    excType: type[BaseException] | None,
    excValue: BaseException | None,
    traceback: TracebackType | None
  ) -> None:
    """Drains pending records before closing logging handlers.

    Args:
      excType (type[BaseException] | None): Exception type.
      excValue (BaseException | None): Exception instance.
      traceback (TracebackType | None): Exception traceback.
    """

    #
    try:

      #
      if self.listener is not None:
        self.listener.stop()
        self.listener = None
    finally:
      logging.shutdown()
