#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Manages SQL Server connections and parameterized SQL script execution.
#=======================================================================================================================
from pathlib import Path
from collections.abc import Sequence

import pyodbc

from domain.configuration.databaseConfig import DatabaseConfig


class SqlServer:
  """Provides reusable SQL Server connection and execution operations."""

  #
  def __init__(self, config: DatabaseConfig) -> None:
    """Receives the database connection configuration."""
    self.config      = config
    self.connection: pyodbc.Connection | None = None

  #
  def Connect(self) -> None:
    """Opens a connection using integrated Windows authentication."""

    #
    if self.connection is not None:
      return

    #
    config = self.config
    values = (
      ("DRIVER", config.driver),
      ("SERVER", config.server),
      ("DATABASE", config.database),
      ("Trusted_Connection", "yes"),
      ("Encrypt", "yes" if config.encrypt else "no"),
      ("TrustServerCertificate", "yes" if config.trustServerCertificate else "no")
    )
    connectionString = ";".join(key + "={" + value.replace("}", "}}") + "}" for key, value in values)
    connection       = pyodbc.connect(connectionString, autocommit=False, timeout=config.timeoutSeconds)
    try:
      connection.timeout = config.timeoutSeconds
    except Exception:
      connection.close()
      raise

    self.connection = connection

  #
  def Disconnect(self) -> None:
    """Closes the current connection without committing pending work."""

    #
    if self.connection is not None:
      connection      = self.connection
      self.connection = None
      connection.close()

  #
  def GetConnection(self) -> pyodbc.Connection:
    """Returns the active connection or reports an invalid lifecycle."""

    #
    if self.connection is None:
      raise RuntimeError("SQL Server is not connected")

    return self.connection

  #
  def Execute(self, scriptPath: Path, parameters: Sequence[object] = ()) -> tuple[tuple[object, ...], ...]:
    """Executes a parameterized SQL script and returns its result rows.

    Args:
      scriptPath: Path to an execution script.
      parameters: Bound ODBC parameter values.

    Returns:
      Rows from the first tabular result, or an empty tuple.
    """
    sql    = scriptPath.read_text(encoding="utf-8")
    cursor = self.GetConnection().cursor()

    #
    try:
      cursor.execute(sql, *parameters)

      #
      while cursor.description is None:
        if not cursor.nextset():
          return ()

      return tuple(tuple(row) for row in cursor.fetchall())
    finally:
      cursor.close()

  #
  def ExecuteMany(self, scriptPath: Path, parameters: Sequence[Sequence[object]]) -> None:
    """Executes a parameterized script for multiple parameter sets."""
    sql    = scriptPath.read_text(encoding="utf-8")
    cursor = self.GetConnection().cursor()

    #
    try:
      cursor.executemany(sql, parameters)
    finally:
      cursor.close()

  #
  def Commit(self) -> None:
    """Commits the active transaction."""
    self.GetConnection().commit()

  #
  def Rollback(self) -> None:
    """Rolls back the active transaction."""
    self.GetConnection().rollback()
