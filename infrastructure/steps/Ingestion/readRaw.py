#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Reads and decodes complete V14 captures in bounded batches.
#=======================================================================================================================
from collections.abc import Iterator

from application.abc.baseIngestionStep import BaseIngestionStep
from domain.configuration.storageConfig import StorageConfig
from domain.models.rawBatch import RawBatch
from domain.models.rawSample import RawSample
from domain.models.rawWheel import RawWheel
from domain.models.rawParticipant import RawParticipant
from domain.models.rawValueException import RawValueException
from domain.models.stintSource import StintSource
from infrastructure.services.ams2Decoder import Ams2Decoder


class ReadRaw(BaseIngestionStep):
  """Reads original fields without normalization."""

  #
  def __init__(self, config: StorageConfig) -> None:
    """Receives source settings."""
    self.config  = config
    self.decoder = Ams2Decoder()

  #
  def Process(self, data: object) -> Iterator[RawBatch]:
    """Returns a lazy iterator of relational batches."""

    #
    if not isinstance(data, tuple) or not all(isinstance(stint, StintSource) for stint in data):
      raise TypeError("Expected stint sources")

    return self.ReadBatches(data)

  #
  def ReadBatches(self, stints: tuple[StintSource, ...]) -> Iterator[RawBatch]:
    """Decodes files in numeric order without changing them."""

    #
    for stint in stints:
      samples: list[RawSample]             = []
      wheels: list[RawWheel]               = []
      participants: list[RawParticipant]   = []
      exceptions: list[RawValueException]  = []

      #
      entries = sorted(
        (entry for entry in stint.path.iterdir() if entry.is_file() and entry.suffix.lower() == ".bin"),
        key=lambda entry: (int(entry.stem), entry.name)
      )
      for entry in entries:

        #
        before  = entry.stat()
        payload = entry.read_bytes()
        after   = entry.stat()
        if before.st_size != after.st_size or before.st_mtime_ns != after.st_mtime_ns or len(payload) != self.config.sampleSize:
          raise ValueError(f"Incomplete or changing source: {entry}")

        sample, wheelRows, participantRows, exceptionRows = self.decoder.Decode(payload, int(entry.stem), entry.name)
        samples.append(sample)
        wheels.extend(wheelRows)
        participants.extend(participantRows)
        exceptions.extend(exceptionRows)

        #
        if len(samples) == self.config.batchSize:
          yield RawBatch(stint, tuple(samples), tuple(wheels), tuple(participants), tuple(exceptions))
          samples.clear()
          wheels.clear()
          participants.clear()
          exceptions.clear()

      #
      if samples:
        yield RawBatch(stint, tuple(samples), tuple(wheels), tuple(participants), tuple(exceptions))
