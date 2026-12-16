USE [master];
GO
IF DB_ID(N'Bono') IS NULL
  CREATE DATABASE [Bono];
GO

USE [Bono];
GO
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO
CREATE TABLE [dbo].[Stint] (
  [id] BIGINT IDENTITY(1,1) NOT NULL,
  [sourceStintId] NVARCHAR(64) NOT NULL,
  [sourcePath] NVARCHAR(400) COLLATE Latin1_General_100_BIN2 NOT NULL,
  CONSTRAINT [PK_Stint] PRIMARY KEY ([id]),
  CONSTRAINT [UQ_Stint_sourcePath] UNIQUE ([sourcePath])
);
GO

USE [Bono];
GO
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO
CREATE TABLE [dbo].[RawSample] (
  [stintId] BIGINT NOT NULL,
  [sampleIndex] BIGINT NOT NULL,
  [fileName] NVARCHAR(255) NOT NULL,
  [sourceSha256] BINARY(32) NOT NULL,
  [version] BIGINT NOT NULL,
  [buildVersionNumber] BIGINT NOT NULL,
  [gameState] BIGINT NOT NULL,
  [sessionState] BIGINT NOT NULL,
  [raceState] BIGINT NOT NULL,
  [viewedParticipantIndex] INT NOT NULL,
  [numParticipants] INT NOT NULL,
  [unfilteredThrottle] REAL NULL,
  [unfilteredBrake] REAL NULL,
  [unfilteredSteering] REAL NULL,
  [unfilteredClutch] REAL NULL,
  [carName] BINARY(64) NOT NULL,
  [carClassName] BINARY(64) NOT NULL,
  [lapsInEvent] BIGINT NOT NULL,
  [trackLocation] BINARY(64) NOT NULL,
  [trackVariation] BINARY(64) NOT NULL,
  [trackLength] REAL NULL,
  [numSectors] INT NOT NULL,
  [lapInvalidated] BIT NOT NULL,
  [bestLapTime] REAL NULL,
  [lastLapTime] REAL NULL,
  [currentTime] REAL NULL,
  [splitTimeAhead] REAL NULL,
  [splitTimeBehind] REAL NULL,
  [splitTime] REAL NULL,
  [eventTimeRemaining] REAL NULL,
  [personalFastestLapTime] REAL NULL,
  [worldFastestLapTime] REAL NULL,
  [currentSector1Time] REAL NULL,
  [currentSector2Time] REAL NULL,
  [currentSector3Time] REAL NULL,
  [fastestSector1Time] REAL NULL,
  [fastestSector2Time] REAL NULL,
  [fastestSector3Time] REAL NULL,
  [personalFastestSector1Time] REAL NULL,
  [personalFastestSector2Time] REAL NULL,
  [personalFastestSector3Time] REAL NULL,
  [worldFastestSector1Time] REAL NULL,
  [worldFastestSector2Time] REAL NULL,
  [worldFastestSector3Time] REAL NULL,
  [highestFlagColour] BIGINT NOT NULL,
  [highestFlagReason] BIGINT NOT NULL,
  [pitMode] BIGINT NOT NULL,
  [pitSchedule] BIGINT NOT NULL,
  [carFlags] BIGINT NOT NULL,
  [oilTempCelsius] REAL NULL,
  [oilPressureKPa] REAL NULL,
  [waterTempCelsius] REAL NULL,
  [waterPressureKPa] REAL NULL,
  [fuelPressureKPa] REAL NULL,
  [fuelLevel] REAL NULL,
  [fuelCapacity] REAL NULL,
  [speed] REAL NULL,
  [rpm] REAL NULL,
  [maxRPM] REAL NULL,
  [brake] REAL NULL,
  [throttle] REAL NULL,
  [clutch] REAL NULL,
  [steering] REAL NULL,
  [gear] INT NOT NULL,
  [numGears] INT NOT NULL,
  [odometerKM] REAL NULL,
  [antiLockActive] BIT NOT NULL,
  [lastOpponentCollisionIndex] INT NOT NULL,
  [lastOpponentCollisionMagnitude] REAL NULL,
  [boostActive] BIT NOT NULL,
  [boostAmount] REAL NULL,
  [orientationX] REAL NULL,
  [orientationY] REAL NULL,
  [orientationZ] REAL NULL,
  [localVelocityX] REAL NULL,
  [localVelocityY] REAL NULL,
  [localVelocityZ] REAL NULL,
  [worldVelocityX] REAL NULL,
  [worldVelocityY] REAL NULL,
  [worldVelocityZ] REAL NULL,
  [angularVelocityX] REAL NULL,
  [angularVelocityY] REAL NULL,
  [angularVelocityZ] REAL NULL,
  [localAccelerationX] REAL NULL,
  [localAccelerationY] REAL NULL,
  [localAccelerationZ] REAL NULL,
  [worldAccelerationX] REAL NULL,
  [worldAccelerationY] REAL NULL,
  [worldAccelerationZ] REAL NULL,
  [extentsCentreX] REAL NULL,
  [extentsCentreY] REAL NULL,
  [extentsCentreZ] REAL NULL,
  [crashState] BIGINT NOT NULL,
  [aeroDamage] REAL NULL,
  [engineDamage] REAL NULL,
  [ambientTemperature] REAL NULL,
  [trackTemperature] REAL NULL,
  [rainDensity] REAL NULL,
  [windSpeed] REAL NULL,
  [windDirectionX] REAL NULL,
  [windDirectionY] REAL NULL,
  [cloudBrightness] REAL NULL,
  [sequenceNumber] BIGINT NOT NULL,
  [engineSpeed] REAL NULL,
  [engineTorque] REAL NULL,
  [wings0] REAL NULL,
  [wings1] REAL NULL,
  [handBrake] REAL NULL,
  [enforcedPitStopLap] INT NOT NULL,
  [translatedTrackLocation] BINARY(64) NOT NULL,
  [translatedTrackVariation] BINARY(64) NOT NULL,
  [brakeBias] REAL NULL,
  [turboBoostPressure] REAL NULL,
  [snowDensity] REAL NULL,
  [sessionDuration] REAL NULL,
  [sessionAdditionalLaps] INT NOT NULL,
  [drsState] BIGINT NOT NULL,
  [joyPad0] BIGINT NOT NULL,
  [dPad] BIGINT NOT NULL,
  [antiLockSetting] INT NOT NULL,
  [tractionControlSetting] INT NOT NULL,
  [ersDeploymentMode] INT NOT NULL,
  [ersAutoModeEnabled] BIT NOT NULL,
  [clutchTemp] REAL NULL,
  [clutchWear] REAL NULL,
  [clutchOverheated] BIT NOT NULL,
  [clutchSlipping] BIT NOT NULL,
  [yellowFlagState] INT NOT NULL,
  [sessionIsPrivate] BIT NOT NULL,
  [launchStage] INT NOT NULL,
  CONSTRAINT [PK_RawSample] PRIMARY KEY ([stintId], [sampleIndex]),
  CONSTRAINT [FK_RawSample_Stint] FOREIGN KEY ([stintId]) REFERENCES [dbo].[Stint] ([id]),
  CONSTRAINT [CK_RawSample_version] CHECK ([version] = 14),
  CONSTRAINT [CK_RawSample_sampleIndex] CHECK ([sampleIndex] >= 0)
);
GO

USE [Bono];
GO
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO
CREATE TABLE [dbo].[RawWheel] (
  [stintId] BIGINT NOT NULL,
  [sampleIndex] BIGINT NOT NULL,
  [wheelIndex] TINYINT NOT NULL,
  [tyreFlags] BIGINT NOT NULL,
  [terrain] BIGINT NOT NULL,
  [tyreY] REAL NULL,
  [tyreRPS] REAL NULL,
  [tyreSlipSpeed] REAL NULL,
  [tyreTemp] REAL NULL,
  [tyreGrip] REAL NULL,
  [tyreHeightAboveGround] REAL NULL,
  [tyreLateralStiffness] REAL NULL,
  [tyreWear] REAL NULL,
  [brakeDamage] REAL NULL,
  [suspensionDamage] REAL NULL,
  [brakeTempCelsius] REAL NULL,
  [tyreTreadTemp] REAL NULL,
  [tyreLayerTemp] REAL NULL,
  [tyreCarcassTemp] REAL NULL,
  [tyreRimTemp] REAL NULL,
  [tyreInternalAirTemp] REAL NULL,
  [wheelLocalPositionY] REAL NULL,
  [suspensionTravel] REAL NULL,
  [suspensionVelocity] REAL NULL,
  [airPressure] REAL NULL,
  [tyreCompound] BINARY(40) NOT NULL,
  [tyreTempLeft] REAL NULL,
  [tyreTempCenter] REAL NULL,
  [tyreTempRight] REAL NULL,
  [rideHeight] REAL NULL,
  CONSTRAINT [PK_RawWheel] PRIMARY KEY ([stintId], [sampleIndex], [wheelIndex]),
  CONSTRAINT [FK_RawWheel_RawSample] FOREIGN KEY ([stintId], [sampleIndex]) REFERENCES [dbo].[RawSample] ([stintId], [sampleIndex]),
  CONSTRAINT [CK_RawWheel_index] CHECK ([wheelIndex] BETWEEN 0 AND 3)
);
GO

USE [Bono];
GO
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO
CREATE TABLE [dbo].[RawParticipant] (
  [stintId] BIGINT NOT NULL,
  [sampleIndex] BIGINT NOT NULL,
  [participantIndex] TINYINT NOT NULL,
  [isActive] BIT NOT NULL,
  [name] BINARY(64) NOT NULL,
  [worldPositionX] REAL NULL,
  [worldPositionY] REAL NULL,
  [worldPositionZ] REAL NULL,
  [currentLapDistance] REAL NULL,
  [racePosition] BIGINT NOT NULL,
  [lapsCompleted] BIGINT NOT NULL,
  [currentLap] BIGINT NOT NULL,
  [currentSector] INT NOT NULL,
  [currentSector1Times] REAL NULL,
  [currentSector2Times] REAL NULL,
  [currentSector3Times] REAL NULL,
  [fastestSector1Times] REAL NULL,
  [fastestSector2Times] REAL NULL,
  [fastestSector3Times] REAL NULL,
  [fastestLapTimes] REAL NULL,
  [lastLapTimes] REAL NULL,
  [lapsInvalidated] BIT NOT NULL,
  [raceStates] BIGINT NOT NULL,
  [pitModes] BIGINT NOT NULL,
  [orientationsX] REAL NULL,
  [orientationsY] REAL NULL,
  [orientationsZ] REAL NULL,
  [speeds] REAL NULL,
  [carNames] BINARY(64) NOT NULL,
  [carClassNames] BINARY(64) NOT NULL,
  [pitSchedules] BIGINT NOT NULL,
  [highestFlagColours] BIGINT NOT NULL,
  [highestFlagReasons] BIGINT NOT NULL,
  [nationalities] BIGINT NOT NULL,
  CONSTRAINT [PK_RawParticipant] PRIMARY KEY ([stintId], [sampleIndex], [participantIndex]),
  CONSTRAINT [FK_RawParticipant_RawSample] FOREIGN KEY ([stintId], [sampleIndex]) REFERENCES [dbo].[RawSample] ([stintId], [sampleIndex]),
  CONSTRAINT [CK_RawParticipant_index] CHECK ([participantIndex] BETWEEN 0 AND 63)
);
GO

USE [Bono];
GO
SET ANSI_NULLS ON;
SET QUOTED_IDENTIFIER ON;
GO
CREATE TABLE [dbo].[RawValueException] (
  [stintId] BIGINT NOT NULL,
  [sampleIndex] BIGINT NOT NULL,
  [scope] TINYINT NOT NULL,
  [slotIndex] TINYINT NOT NULL,
  [fieldName] VARCHAR(64) COLLATE Latin1_General_100_BIN2 NOT NULL,
  [rawBits] VARBINARY(4) NOT NULL,
  CONSTRAINT [PK_RawValueException] PRIMARY KEY ([stintId], [sampleIndex], [scope], [slotIndex], [fieldName]),
  CONSTRAINT [FK_RawValueException_RawSample] FOREIGN KEY ([stintId], [sampleIndex]) REFERENCES [dbo].[RawSample] ([stintId], [sampleIndex]),
  CONSTRAINT [CK_RawValueException_scope] CHECK (([scope] = 0 AND [slotIndex] = 0) OR ([scope] = 1 AND [slotIndex] BETWEEN 0 AND 3) OR ([scope] = 2 AND [slotIndex] BETWEEN 0 AND 63)),
  CONSTRAINT [CK_RawValueException_size] CHECK (DATALENGTH([rawBits]) IN (1,4))
);
GO
