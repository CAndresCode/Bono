#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Represents and serializes the SQL Server ODBC connection settings.
#=======================================================================================================================
from dataclasses import dataclass

# Domain
from domain.configuration.databaseConfig import DatabaseConfig
from domain.enums.databaseAuthentication import DatabaseAuthentication

@dataclass(frozen=True, slots=True)
class SqlConnectionString:
  """Represents a typed ODBC connection string."""

  config:  DatabaseConfig

  #
  def Escape(self, value: str) -> str:
    """Escapes an ODBC attribute value.

    Args:
      value (str): Unescaped connection attribute value.

    Returns:
      str: Braced and escaped ODBC attribute value.
    """
    return "{" + value.replace("}", "}}") + "}"

  #
  def Build(self) -> str:
    """Serializes the configured attributes at the ODBC boundary.

    Returns:
      str: ODBC connection string.

    Raises:
      ValueError: If the authentication mode is unsupported.
    """
    #
    if self.config.authentication is not DatabaseAuthentication.windows:
      raise ValueError("Unsupported database authentication")

    return (
      f"DRIVER={self.Escape(self.config.driver)};"
      f"SERVER={self.Escape(self.config.server)};"
      f"DATABASE={self.Escape(self.config.database)};"
      f"Trusted_Connection={self.Escape('yes')};"
      f"Encrypt={self.Escape('yes' if self.config.encrypt else 'no')};"
      f"TrustServerCertificate={self.Escape('yes' if self.config.trustServerCertificate else 'no')}"
    )
