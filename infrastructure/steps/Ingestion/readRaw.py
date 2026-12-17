#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Reads complete original BIN files in bounded batches.
#=======================================================================================================================
import logging
from hashlib import sha256
from time import perf_counter
from collections.abc import Iterator
from typing import Final

# Domain
from domain.configuration.storageConfig import StorageConfig
from domain.configuration.diagnosticsConfig import DiagnosticsConfig
from domain.models.rawBatch import RawBatch
from domain.models.rawSample import RawSample
from domain.models.stintSource import StintSource

# Application
from application.abc.baseIngestionStep import BaseIngestionStep

class ReadRaw(BaseIngestionStep):
  """Reads original fields without normalization."""

  sourceExtension: Final[str] = ".bin"

  #
  def __init__(self, config: StorageConfig, diagnostics: DiagnosticsConfig) -> None:
    """Initializes the binary file reader.

    Args:
      config (StorageConfig): Source path and batch settings.
      diagnostics (DiagnosticsConfig): Application diagnostics settings.
    """
    self.config       = config
    self.diagnostics  = diagnostics
    self.logger       = logging.getLogger(diagnostics.loggerName)

  #
  def Process(self, data: object) -> Iterator[RawBatch]:
    """Returns a lazy iterator of binary batches.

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
    """Reads files in numeric order without changing them.

    Args:
      stints (tuple[StintSource, ...]): Source stints to process.

    Yields:
      RawBatch: Bounded collection of decoded records for one stint.

    Raises:
      OSError: If a source file cannot be accessed.
      ValueError: If a source file changes or is incomplete.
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
    """Reads and times complete files for each bounded batch.

    Args:
      stint (StintSource): Source directory to read.

    Yields:
      RawBatch: Binary batch ready for persistence.
    """
    start:    float | None       = None
    samples:  list[RawSample]   = []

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
        or len(payload) != after.st_size
        or not payload
      ):
        raise ValueError(f"Incomplete or changing source: {entry}")

      #
      sample = RawSample(
        stintId       = stint.stintId,
        sampleIndex   = int(entry.stem),
        fileName      = entry.name,
        sourcePath    = str(entry.resolve()),
        payload       = payload,
        byteSize      = len(payload),
        sourceSha256  = sha256(payload).digest()
      )
      samples.append(sample)

      #
      if len(samples) == self.config.batchSize:
        self.logger.debug(
          self.diagnostics.readEnd,
          stint.stintId,
          len(samples),
          perf_counter() - start
        )
        yield RawBatch(stint, tuple(samples))
        samples.clear()
        start = None

    #
    if samples and start is not None:
      self.logger.debug(
        self.diagnostics.readEnd,
        stint.stintId,
        len(samples),
        perf_counter() - start
      )
      yield RawBatch(stint, tuple(samples))
