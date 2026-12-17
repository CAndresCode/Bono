#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Reads and decodes complete V14 captures in bounded batches.
#=======================================================================================================================
import logging
from time import perf_counter
from collections.abc import Iterator
from typing import Final

# Domain
from domain.configuration.storageConfig import StorageConfig
from domain.configuration.diagnosticsConfig import DiagnosticsConfig
from domain.models.rawBatch import RawBatch
from domain.models.rawSample import RawSample
from domain.models.rawWheel import RawWheel
from domain.models.rawParticipant import RawParticipant
from domain.models.rawValueException import RawValueException
from domain.models.stintSource import StintSource

# Application
from application.abc.baseIngestionStep import BaseIngestionStep

# Infrastructure
from infrastructure.models.ams2SharedMemoryV14 import Ams2SharedMemoryV14
from infrastructure.services.ams2Decoder import Ams2Decoder

class ReadRaw(BaseIngestionStep):
  """Reads original fields without normalization."""

  sourceExtension: Final[str] = ".bin"

  #
  def __init__(self, config: StorageConfig, diagnostics: DiagnosticsConfig) -> None:
    """Initializes the raw reader and decoder.

    Args:
      config (StorageConfig): Source path and batch settings.
      diagnostics (DiagnosticsConfig): Application diagnostics settings.
    """
    self.config       = config
    self.decoder      = Ams2Decoder()
    self.diagnostics  = diagnostics
    self.logger       = logging.getLogger(diagnostics.loggerName)

  #
  def Process(self, data: object) -> Iterator[RawBatch]:
    """Returns a lazy iterator of relational batches.

    Args:
      data (object): Tuple of discovered stint sources.

    Returns:
      Iterator[RawBatch]: Iterator yielding decoded relational batches.

    Raises:
      TypeError: If the input is not a tuple of stint sources.
    """

    #
    if not isinstance(data, tuple) or not all(isinstance(stint, StintSource) for stint in data):
      raise TypeError("Expected stint sources")

    return self.ReadBatches(data)

  #
  def ReadBatches(self, stints: tuple[StintSource, ...]) -> Iterator[RawBatch]:
    """Decodes files in numeric order without changing them.

    Args:
      stints (tuple[StintSource, ...]): Source stints to process.

    Yields:
      RawBatch: Bounded collection of decoded records for one stint.

    Raises:
      OSError: If a source file cannot be accessed.
      ValueError: If a source file changes, is incomplete or uses an unsupported layout.
    """

    #
    for stint in stints:
      self.logger.info(self.diagnostics.stintStart, stint.stintId, extra={"separatorBefore": True})

      #
      try:
        yield from self.ReadStint(stint)
      except Exception:
        self.logger.exception(self.diagnostics.readFailure, stint.stintId)
        raise
      else:
        self.logger.info(self.diagnostics.stintEnd, stint.stintId, extra={"separatorAfter": True})

  #
  def ReadStint(self, stint: StintSource) -> Iterator[RawBatch]:
    """Reads and times actual decoding work for each bounded batch.

    Args:
      stint (StintSource): Source directory to decode.

    Yields:
      RawBatch: Decoded batch ready for persistence.
    """
    start: float | None = None
    samples: list[RawSample]             = []
    wheels: list[RawWheel]               = []
    participants: list[RawParticipant]   = []
    exceptions: list[RawValueException]  = []

    #
    entries = sorted(
      (entry for entry in stint.path.iterdir() if entry.is_file() and entry.suffix.lower() == self.sourceExtension),
      key=lambda entry: (int(entry.stem), entry.name)
    )
    for entry in entries:

      #
      if start is None:
        start = perf_counter()
        self.logger.debug(self.diagnostics.readStart, stint.stintId)

      #
      before  = entry.stat()
      payload = entry.read_bytes()
      after   = entry.stat()
      if (
        before.st_size != after.st_size
        or before.st_mtime_ns != after.st_mtime_ns
        or len(payload) != Ams2SharedMemoryV14.sampleSize
      ):
        raise ValueError(f"Incomplete or changing source: {entry}")

      sample, wheelRows, participantRows, exceptionRows = self.decoder.Decode(payload, int(entry.stem), entry.name)
      samples.append(sample)
      wheels.extend(wheelRows)
      participants.extend(participantRows)
      exceptions.extend(exceptionRows)

      #
      if len(samples) == self.config.batchSize:
        self.logger.debug(self.diagnostics.readEnd, stint.stintId, len(samples), perf_counter() - start)
        yield RawBatch(
          stint,
          tuple(samples),
          tuple(wheels),
          tuple(participants),
          tuple(exceptions)
        )
        samples.clear()
        wheels.clear()
        participants.clear()
        exceptions.clear()
        start = None

    #
    if samples:
      self.logger.debug(self.diagnostics.readEnd, stint.stintId, len(samples), perf_counter() - start)
      yield RawBatch(
        stint,
        tuple(samples),
        tuple(wheels),
        tuple(participants),
        tuple(exceptions)
      )
