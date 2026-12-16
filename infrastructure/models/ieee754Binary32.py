#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines intrinsic IEEE 754 binary32 representation constants.
#=======================================================================================================================
from typing import Final


class Ieee754Binary32:
  """Defines the IEEE 754 binary32 little-endian representation."""

  negativeZero:        Final[bytes]  = b"\x00\x00\x00\x80"
  minimumNormalFloat:  Final[float]  = 2 ** -126
