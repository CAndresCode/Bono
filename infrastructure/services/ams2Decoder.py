#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Decodes all mapped Shared Memory V14 fields without changing source values.
#=======================================================================================================================
import math
import struct
from hashlib import sha256

from domain.models.rawSample import RawSample
from domain.models.rawWheel import RawWheel
from domain.models.rawParticipant import RawParticipant
from domain.models.rawValueException import RawValueException
from infrastructure.models.ams2Field import Ams2Field
from infrastructure.models.ams2SharedMemoryV14 import Ams2SharedMemoryV14


class Ams2Decoder:
  """Decodes the audited binary layout using explicit little-endian offsets."""

  #
  def Decode(self, payload: bytes, sampleIndex: int, fileName: str) -> tuple[RawSample, tuple[RawWheel, ...], tuple[RawParticipant, ...], tuple[RawValueException, ...]]:
    """Decodes one complete source capture.

    Args:
      payload (bytes): Original Shared Memory V14 sample.
      sampleIndex (int): Source sample number.
      fileName (str): Original source file name.

    Returns:
      tuple[RawSample, tuple[RawWheel, ...], tuple[RawParticipant, ...], tuple[RawValueException, ...]]: Sample, wheel, participant and exceptional value records.

    Raises:
      ValueError: If the binary layout or a field type is unsupported.
    """

    #
    layout = Ams2SharedMemoryV14
    if len(payload) != layout.sampleSize or struct.unpack_from("<I", payload)[0] != layout.version:
      raise ValueError("Unsupported Shared Memory layout")

    exceptions: list[RawValueException] = []
    sample = RawSample(sampleIndex, fileName, sha256(payload).digest(), *self.ReadFields(payload, layout.sampleFields, sampleIndex, 0, 0, exceptions))
    wheels = tuple(RawWheel(sampleIndex, slot, *self.ReadFields(payload, layout.wheelFields, sampleIndex, 1, slot, exceptions)) for slot in range(layout.wheelCount))
    participants = tuple(RawParticipant(sampleIndex, slot, *self.ReadFields(payload, layout.participantFields, sampleIndex, 2, slot, exceptions)) for slot in range(layout.participantCount))
    return sample, wheels, participants, tuple(exceptions)

  #
  def ReadFields(self, payload: bytes, fields: tuple[Ams2Field, ...], sampleIndex: int, scope: int, slot: int, exceptions: list[RawValueException]) -> tuple[object, ...]:
    """Reads fields and preserves special float and boolean representations.

    Args:
      payload (bytes): Original source sample.
      fields (tuple[Ams2Field, ...]): Field descriptors for the current record.
      sampleIndex (int): Source sample number.
      scope (int): Record scope for exceptional values.
      slot (int): Record slot within the source array.
      exceptions (list[RawValueException]): Collection receiving exceptional field representations.

    Returns:
      tuple[object, ...]: Decoded values in descriptor order.

    Raises:
      ValueError: If a field type is unsupported.
    """

    #
    values: list[object] = []
    for field in fields:
      offset = field.offset + slot * field.stride
      raw    = payload[offset:offset + field.byteSize]

      #
      match field.kind:
        case "char":
          value = raw
        case "float":
          value = struct.unpack("<f", raw)[0]

          #
          if not math.isfinite(value) or raw == b"\x00\x00\x00\x80" or (value != 0 and abs(value) < 2 ** -126):
            exceptions.append(RawValueException(sampleIndex, scope, slot, field.name, raw))
            value = None
        case "bool":
          value = bool(raw[0])

          #
          if raw[0] not in (0, 1):
            exceptions.append(RawValueException(sampleIndex, scope, slot, field.name, raw))
        case "int":
          value = struct.unpack("<i", raw)[0]
        case "unsigned int":
          value = struct.unpack("<I", raw)[0]
        case _:
          raise ValueError(f"Unsupported field type: {field.kind}")

      values.append(value)

    return tuple(values)
