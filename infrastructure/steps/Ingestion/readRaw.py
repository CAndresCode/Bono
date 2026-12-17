#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Reads and decodes complete V14 captures in bounded batches.
#=======================================================================================================================
from collections.abc import Iterator
from typing import Final

# Domain
from domain.configuration.storageConfig import StorageConfig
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
  def __init__(self, config: StorageConfig) -> None:
    """Initializes the raw reader and decoder.

    Args:
      config (StorageConfig): Source path and batch settings.
    """
    self.config  = config
    self.decoder = Ams2Decoder()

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

      #
      if samples:
        yield RawBatch(
          stint,
          tuple(samples),
          tuple(wheels),
          tuple(participants),
          tuple(exceptions)
        )
