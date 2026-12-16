#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Represents decoded RawWheel values.
#=======================================================================================================================
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RawWheel:
  """Preserves original Shared Memory V14 values."""

  sampleIndex:            int
  wheelIndex:             int
  tyreFlags:              int
  terrain:                int
  tyreY:                  float | None
  tyreRPS:                float | None
  tyreSlipSpeed:          float | None
  tyreTemp:               float | None
  tyreGrip:               float | None
  tyreHeightAboveGround:  float | None
  tyreLateralStiffness:   float | None
  tyreWear:               float | None
  brakeDamage:            float | None
  suspensionDamage:       float | None
  brakeTempCelsius:       float | None
  tyreTreadTemp:          float | None
  tyreLayerTemp:          float | None
  tyreCarcassTemp:        float | None
  tyreRimTemp:            float | None
  tyreInternalAirTemp:    float | None
  wheelLocalPositionY:    float | None
  suspensionTravel:       float | None
  suspensionVelocity:     float | None
  airPressure:            float | None
  tyreCompound:           bytes
  tyreTempLeft:           float | None
  tyreTempCenter:         float | None
  tyreTempRight:          float | None
  rideHeight:             float | None
