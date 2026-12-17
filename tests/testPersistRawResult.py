#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-17
# Purpose: Verifies the typed result mapping for binary persistence.
#=======================================================================================================================
import unittest

# Infrastructure
from infrastructure.models.storedProcedures.results.persistRawResult import PersistRawResult


class TestPersistRawResult(unittest.TestCase):
  """Verifies the stored procedure output contract."""

  #
  def test_valid_result(self) -> None:
    """Maps the two returned counts."""
    result = PersistRawResult.FromRows(((2, 3),))
    self.assertEqual(result.insertedCount, 2)
    self.assertEqual(result.verifiedCount, 3)

  #
  def test_invalid_results(self) -> None:
    """Rejects missing, malformed or incorrectly typed rows."""

    #
    for rows in ((), ((1,),), ((1, 2, 3),), ((True, 2),), (("1", 2),), ((1, 2), (3, 4))):

      #
      with self.subTest(rows=rows):
        with self.assertRaises(ValueError):
          PersistRawResult.FromRows(rows)
