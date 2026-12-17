#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines configurable application diagnostics messages.
#=======================================================================================================================
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DiagnosticsConfig:
  """Defines application logger and message templates."""

  loggerName:        str
  stepStart:         str
  stepFailure:       str
  stepEnd:           str
  persisted:         str
  executionFailure:  str
  started:           str
  stopped:           str
  stintStart:        str
  stintEnd:          str
  batchStart:        str
  batchEnd:          str
  readStart:         str
  readEnd:           str
  readFailure:       str
  batchFailure:      str
