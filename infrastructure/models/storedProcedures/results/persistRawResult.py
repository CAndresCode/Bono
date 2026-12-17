#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Defines the verified result of the raw persistence procedure.
#=======================================================================================================================
from dataclasses import dataclass
from typing import Self

# Infrastructure
from infrastructure.models.databaseParameterTypes import DatabaseRows


@dataclass(frozen=True, slots=True)
class PersistRawResult:
  """Represents the inserted and verified sample counts."""

  insertedCount:  int
  verifiedCount:  int

  #
  @classmethod
  def FromRows(cls, rows: DatabaseRows) -> Self:
    """Maps the stored procedure result to its typed contract.

    Args:
      rows (DatabaseRows): Result rows returned by the database driver.

    Returns:
      Self: Mapped persistence counts.

    Raises:
      ValueError: If the result does not contain exactly one row with two integer counts.
    """

    #
    match rows:
      case ((int(insertedCount), int(verifiedCount)),) if (
        type(insertedCount) is int and type(verifiedCount) is int
      ):
        return cls(insertedCount, verifiedCount)
      case _:
        raise ValueError("Unexpected SQL verification result")
