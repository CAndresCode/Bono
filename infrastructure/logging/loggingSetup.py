#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-17
# Purpose: Provides configurable daily file logging with autonomous rotation and file banners.
#=======================================================================================================================
import logging
import traceback
from datetime import date
from math import isfinite
from pathlib import Path
from threading import Event, Thread
from typing import Final


class DailyFileHandler(logging.Handler):
  """Writes daily log files with configurable banners and autonomous date checks."""

  maxSeparatorWidth: Final[int] = 180

  #
  def __init__(
    self,
    path: str | Path,
    fileNamePrefix: str,
    description: str,
    header: dict,
    footer: dict,
    dateCheckIntervalSeconds: float,
    separator: dict | None = None
  ) -> None:
    """Initializes a daily file handler and its rotation monitor.

    Args:
      path (str | Path): Target log directory.
      fileNamePrefix (str): Prefix of each dated log file.
      description (str): Human-readable handler description.
      header (dict): Opening banner configuration.
      footer (dict): Closing banner configuration.
      dateCheckIntervalSeconds (float): Interval between idle date checks.
      separator (dict | None): Optional section separator width and character.

    Raises:
      ValueError: If the interval, prefix or banner configuration is invalid.
    """

    #
    if not isfinite(dateCheckIntervalSeconds) or dateCheckIntervalSeconds <= 0:
      raise ValueError("Date check interval must be positive and finite")

    #
    if not fileNamePrefix or Path(fileNamePrefix).name != fileNamePrefix or any(
      character in fileNamePrefix for character in '/\\:'
    ):
      raise ValueError("Invalid log file prefix")

    self.header = self.BuildBanner(header)
    self.footer = self.BuildBanner(footer)

    #
    self.separator = None
    if separator is not None:

      #
      width     = separator["width"]
      character = separator["character"]
      if type(width) is not int or not 1 <= width <= self.maxSeparatorWidth or len(character) != 1 or character in "\r\n":
        raise ValueError("Invalid section separator configuration")
      self.separator = character * width
    super().__init__()

    #
    self.path                     = Path(path)
    self.fileNamePrefix           = fileNamePrefix
    self.description              = description
    self.dateCheckIntervalSeconds = dateCheckIntervalSeconds
    self.currentDate              = None
    self.file                     = None
    self.stopEvent                = Event()
    self.monitor                  = Thread(
      target=self.MonitorDate,
      name=f"{fileNamePrefix}-log-rotation",
      daemon=True
    )
    try:
      self.path.mkdir(parents=True, exist_ok=True)
      self.CheckDate()
      self.monitor.start()
    except BaseException:
      self.close()
      raise

  #
  @staticmethod
  def BuildBanner(config: dict) -> str:
    """Builds a fixed-width banner from configuration.

    Args:
      config (dict): Text, width, fill character and edge settings.

    Returns:
      str: Formatted banner.

    Raises:
      ValueError: If the banner cannot fit its configured width.
    """

    #
    text        = config["text"]
    width       = config["width"]
    character   = config["character"]
    edge        = config["edge"]
    innerWidth  = width - 2 * len(edge)
    if len(character) != 1 or innerWidth < len(text) or any(
      "\n" in value or "\r" in value for value in (text, character, edge)
    ):
      raise ValueError("Invalid log banner configuration")
    return edge + text.center(innerWidth, character) + edge

  #
  def MonitorDate(self) -> None:
    """Checks the date independently of the application pipeline."""

    #
    while not self.stopEvent.wait(self.dateCheckIntervalSeconds):
      # Never block on the handler lock: logging.shutdown may hold it while joining.

      #
      if not self.lock.acquire(blocking=False):
        continue

      #
      try:
        self.CheckDate()
      except Exception:
        # Avoid calling logging from the monitor while holding the handler lock.
        traceback.print_exc()
      finally:
        self.lock.release()

  #
  def CheckDate(self) -> None:
    """Rotates the file when the local calendar date changes."""

    #
    self.acquire()
    try:

      #
      if self.stopEvent.is_set():
        return

      #
      currentDate = date.today()
      if currentDate == self.currentDate:
        return

      self.CloseFile()

      #
      path      = self.path / f"{self.fileNamePrefix}_{currentDate:%Y-%m-%d}.log"
      self.file = path.open("a", encoding="utf-8")
      try:
        self.file.write(self.header + "\n")
        self.file.flush()
      except BaseException:
        self.file.close()
        self.file = None
        raise
      self.currentDate = currentDate
    finally:
      self.release()

  #
  def emit(self, record: logging.LogRecord) -> None:
    """Writes a formatted record to the current daily file.

    Args:
      record (logging.LogRecord): Log record to persist.
    """

    #
    self.acquire()
    try:

      #
      if self.stopEvent.is_set():
        return
      self.CheckDate()

      #
      if self.file is not None:

        #
        if self.separator is not None and getattr(record, "separatorBefore", False):
          self.file.write(self.separator + "\n")
        self.file.write(self.format(record) + "\n")

        #
        if self.separator is not None and getattr(record, "separatorAfter", False):
          self.file.write(self.separator + "\n")
        self.file.flush()
    finally:
      self.release()

  #
  def CloseFile(self) -> None:
    """Writes the footer and closes the current file."""

    #
    if self.file is not None:

      #
      try:
        self.file.write(self.footer + "\n\n")
        self.file.flush()
      finally:
        self.file.close()
        self.file         = None
        self.currentDate  = None

  #
  def close(self) -> None:
    """Stops the monitor and closes the file without reopening it."""
    #
    self.stopEvent.set()
    if self.monitor.ident is not None:
      self.monitor.join()

    #
    self.acquire()
    try:
      self.CloseFile()
    finally:
      self.release()
      super().close()
