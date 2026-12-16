#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Reads original binary samples in bounded batches.
#=======================================================================================================================
from collections.abc import Iterator

from application.abc.baseIngestionStep import BaseIngestionStep
from domain.configuration.storageConfig import StorageConfig
from domain.models.rawSample import RawSample
from domain.models.stintSource import StintSource


class ReadRaw(BaseIngestionStep):
  """Reads original bytes without decoding the AMS2 protocol."""

  #
  def __init__(self, config: StorageConfig) -> None:
    """Receives the configured source limits."""
    self.config = config

  #
  def Process(self, data: object) -> Iterator[tuple[RawSample, ...]]:
    """Returns a lazy iterator of bounded sample batches."""

    #
    if not isinstance(data, tuple) or not all(isinstance(stint, StintSource) for stint in data):
      raise TypeError("Expected a tuple of stint sources")

    return self.ReadBatches(data)

  #
  def ReadBatches(self, stints: tuple[StintSource, ...]) -> Iterator[tuple[RawSample, ...]]:
    """Reads numbered BIN files without changing the source."""

    #
    for stint in stints:

      #
      batch: list[RawSample] = []
      entries = sorted(
        (entry for entry in stint.path.iterdir()
          if entry.is_file() and entry.suffix.lower() == ".bin"
          and entry.stem.isascii() and entry.stem.isdecimal()),
        key=lambda entry: (int(entry.stem), entry.name)
      )
      for entry in entries:

        #
        before  = entry.stat()
        payload = entry.read_bytes()
        after   = entry.stat()
        if before.st_size != after.st_size or before.st_mtime_ns != after.st_mtime_ns or len(payload) != self.config.sampleSize:
          raise ValueError(f"Incomplete or changing source file: {entry}")

        batch.append(RawSample(stint.stintId, str(stint.path.resolve()), int(entry.stem), entry.name, payload))

        #
        if len(batch) == self.config.batchSize:
          yield tuple(batch)
          batch.clear()

      #
      if batch:
        yield tuple(batch)
