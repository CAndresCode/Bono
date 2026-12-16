#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Represents decoded RawSample values.
#=======================================================================================================================
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class RawSample:
  """Preserves original Shared Memory V14 values."""

  sampleIndex:                     int
  fileName:                        str
  sourceSha256:                    bytes
  version:                         int
  buildVersionNumber:              int
  gameState:                       int
  sessionState:                    int
  raceState:                       int
  viewedParticipantIndex:          int
  numParticipants:                 int
  unfilteredThrottle:              float | None
  unfilteredBrake:                 float | None
  unfilteredSteering:              float | None
  unfilteredClutch:                float | None
  carName:                         bytes
  carClassName:                    bytes
  lapsInEvent:                     int
  trackLocation:                   bytes
  trackVariation:                  bytes
  trackLength:                     float | None
  numSectors:                      int
  lapInvalidated:                  bool
  bestLapTime:                     float | None
  lastLapTime:                     float | None
  currentTime:                     float | None
  splitTimeAhead:                  float | None
  splitTimeBehind:                 float | None
  splitTime:                       float | None
  eventTimeRemaining:              float | None
  personalFastestLapTime:          float | None
  worldFastestLapTime:             float | None
  currentSector1Time:              float | None
  currentSector2Time:              float | None
  currentSector3Time:              float | None
  fastestSector1Time:              float | None
  fastestSector2Time:              float | None
  fastestSector3Time:              float | None
  personalFastestSector1Time:      float | None
  personalFastestSector2Time:      float | None
  personalFastestSector3Time:      float | None
  worldFastestSector1Time:         float | None
  worldFastestSector2Time:         float | None
  worldFastestSector3Time:         float | None
  highestFlagColour:               int
  highestFlagReason:               int
  pitMode:                         int
  pitSchedule:                     int
  carFlags:                        int
  oilTempCelsius:                  float | None
  oilPressureKPa:                  float | None
  waterTempCelsius:                float | None
  waterPressureKPa:                float | None
  fuelPressureKPa:                 float | None
  fuelLevel:                       float | None
  fuelCapacity:                    float | None
  speed:                           float | None
  rpm:                             float | None
  maxRPM:                          float | None
  brake:                           float | None
  throttle:                        float | None
  clutch:                          float | None
  steering:                        float | None
  gear:                            int
  numGears:                        int
  odometerKM:                      float | None
  antiLockActive:                  bool
  lastOpponentCollisionIndex:      int
  lastOpponentCollisionMagnitude:  float | None
  boostActive:                     bool
  boostAmount:                     float | None
  orientationX:                    float | None
  orientationY:                    float | None
  orientationZ:                    float | None
  localVelocityX:                  float | None
  localVelocityY:                  float | None
  localVelocityZ:                  float | None
  worldVelocityX:                  float | None
  worldVelocityY:                  float | None
  worldVelocityZ:                  float | None
  angularVelocityX:                float | None
  angularVelocityY:                float | None
  angularVelocityZ:                float | None
  localAccelerationX:              float | None
  localAccelerationY:              float | None
  localAccelerationZ:              float | None
  worldAccelerationX:              float | None
  worldAccelerationY:              float | None
  worldAccelerationZ:              float | None
  extentsCentreX:                  float | None
  extentsCentreY:                  float | None
  extentsCentreZ:                  float | None
  crashState:                      int
  aeroDamage:                      float | None
  engineDamage:                    float | None
  ambientTemperature:              float | None
  trackTemperature:                float | None
  rainDensity:                     float | None
  windSpeed:                       float | None
  windDirectionX:                  float | None
  windDirectionY:                  float | None
  cloudBrightness:                 float | None
  sequenceNumber:                  int
  engineSpeed:                     float | None
  engineTorque:                    float | None
  wings0:                          float | None
  wings1:                          float | None
  handBrake:                       float | None
  enforcedPitStopLap:              int
  translatedTrackLocation:         bytes
  translatedTrackVariation:        bytes
  brakeBias:                       float | None
  turboBoostPressure:              float | None
  snowDensity:                     float | None
  sessionDuration:                 float | None
  sessionAdditionalLaps:           int
  drsState:                        int
  joyPad0:                         int
  dPad:                            int
  antiLockSetting:                 int
  tractionControlSetting:          int
  ersDeploymentMode:               int
  ersAutoModeEnabled:              bool
  clutchTemp:                      float | None
  clutchWear:                      float | None
  clutchOverheated:                bool
  clutchSlipping:                  bool
  yellowFlagState:                 int
  sessionIsPrivate:                bool
  launchStage:                     int
