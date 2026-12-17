#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Represents an original binary file and its integrity metadata.
#=======================================================================================================================
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RawSample:
  """Represents a complete original BIN file without decoding."""

  stintId:       str
  sampleIndex:   int
  fileName:      str
  sourcePath:    str
  payload:       bytes
  byteSize:      int
  sourceSha256:  bytes
