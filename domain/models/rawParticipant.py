#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Represents decoded RawParticipant values.
#=======================================================================================================================
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RawParticipant:
  """Preserves original Shared Memory V14 values."""

  sampleIndex:          int
  participantIndex:     int
  isActive:             bool
  name:                 bytes
  worldPositionX:       float | None
  worldPositionY:       float | None
  worldPositionZ:       float | None
  currentLapDistance:   float | None
  racePosition:         int
  lapsCompleted:        int
  currentLap:           int
  currentSector:        int
  currentSector1Times:  float | None
  currentSector2Times:  float | None
  currentSector3Times:  float | None
  fastestSector1Times:  float | None
  fastestSector2Times:  float | None
  fastestSector3Times:  float | None
  fastestLapTimes:      float | None
  lastLapTimes:         float | None
  lapsInvalidated:      bool
  raceStates:           int
  pitModes:             int
  orientationsX:        float | None
  orientationsY:        float | None
  orientationsZ:        float | None
  speeds:               float | None
  carNames:             bytes
  carClassNames:        bytes
  pitSchedules:         int
  highestFlagColours:   int
  highestFlagReasons:   int
  nationalities:        int
