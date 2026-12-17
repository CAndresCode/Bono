#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Verifies typed ODBC connection string serialization.
#=======================================================================================================================
import unittest

# Domain
from domain.configuration.databaseConfig import DatabaseConfig
from domain.enums.databaseAuthentication import DatabaseAuthentication

# Infrastructure
from infrastructure.models.sqlConnectionString import SqlConnectionString

class TestSqlConnectionString(unittest.TestCase):
  """Verifies connection attributes without a database."""

  #
  def test_default_settings(self) -> None:
    """Preserves the existing connection string contract."""

    #
    config = DatabaseConfig(
      ".",
      "Bono",
      120,
      "ODBC Driver 18 for SQL Server",
      True,
      False,
      "",
      DatabaseAuthentication.windows
    )
    self.assertEqual(
      SqlConnectionString(config).Build(),
      "DRIVER={ODBC Driver 18 for SQL Server};SERVER={.};DATABASE={Bono};"
      "Trusted_Connection={yes};Encrypt={yes};TrustServerCertificate={no}"
    )

  #
  def test_escape_and_flags(self) -> None:
    """Escapes delimiters and preserves configured security flags."""

    #
    config = DatabaseConfig(
      "host;instance}",
      "Bono",
      120,
      "ODBC Driver 18 for SQL Server",
      False,
      True,
      "",
      DatabaseAuthentication.windows
    )
    self.assertEqual(
      SqlConnectionString(config).Build(),
      "DRIVER={ODBC Driver 18 for SQL Server};SERVER={host;instance}}};DATABASE={Bono};"
      "Trusted_Connection={yes};Encrypt={no};TrustServerCertificate={yes}"
    )
