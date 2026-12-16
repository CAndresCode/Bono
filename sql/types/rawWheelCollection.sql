USE [Bono];
GO
IF TYPE_ID(N'dbo.RawWheelCollection') IS NULL
  CREATE TYPE dbo.RawWheelCollection AS TABLE (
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
    PRIMARY KEY ([sampleIndex], [wheelIndex])
  );
GO
