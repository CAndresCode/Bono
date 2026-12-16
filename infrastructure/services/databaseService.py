#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Manages database connections and parameterized SQL script execution.
#=======================================================================================================================
from pathlib import Path
from collections.abc import Sequence

import pyodbc

from domain.configuration.databaseConfig import DatabaseConfig
from infrastructure.models.sqlConnectionString import SqlConnectionString


class DatabaseService:
  """Provides reusable database connection and execution operations."""

  #
  def __init__(self, config: DatabaseConfig) -> None:
    """Initializes the database service.

    Args:
      config (DatabaseConfig): Database connection settings.
    """
    self.config      = config
    self.connection: pyodbc.Connection | None = None

  #
  def Connect(self) -> None:
    """Opens a connection using integrated Windows authentication.

    Raises:
      pyodbc.Error: If the connection cannot be opened or configured.
    """

    #
    if self.connection is not None:
      return

    #
    connectionString  = SqlConnectionString(self.config).Build()
    connection        = pyodbc.connect(connectionString, autocommit=False, timeout=self.config.timeoutSeconds)
    try:
      connection.timeout = self.config.timeoutSeconds
    except Exception:
      connection.close()
      raise

    self.connection = connection

  #
  def Disconnect(self) -> None:
    """Closes the current connection without committing pending work.

    Raises:
      pyodbc.Error: If closing the connection fails.
    """

    #
    if self.connection is not None:
      connection      = self.connection
      self.connection = None
      connection.close()

  #
  def GetConnection(self) -> pyodbc.Connection:
    """Returns the active database connection.

    Returns:
      pyodbc.Connection: Active database connection.

    Raises:
      RuntimeError: If the service is not connected.
    """

    #
    if self.connection is None:
      raise RuntimeError("SQL Server is not connected")

    return self.connection

  #
  def Execute(self, scriptPath: Path, parameters: Sequence[object] = ()) -> tuple[tuple[object, ...], ...]:
    """Executes a parameterized SQL script and returns its result rows.

    Args:
      scriptPath (Path): Path to the SQL execution script.
      parameters (Sequence[object]): Bound ODBC parameter values.

    Returns:
      tuple[tuple[object, ...], ...]: Rows from the first tabular result, or an empty tuple.

    Raises:
      OSError: If the SQL script cannot be read.
      RuntimeError: If the service is not connected.
      pyodbc.Error: If database execution or result retrieval fails.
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
    """Executes a parameterized SQL script for multiple parameter sets.

    Args:
      scriptPath (Path): Path to the SQL execution script.
      parameters (Sequence[Sequence[object]]): Parameter sets to execute.

    Raises:
      OSError: If the SQL script cannot be read.
      RuntimeError: If the service is not connected.
      pyodbc.Error: If database execution fails.
    """
    sql    = scriptPath.read_text(encoding="utf-8")
    cursor = self.GetConnection().cursor()

    #
    try:
      cursor.executemany(sql, parameters)
    finally:
      cursor.close()

  #
  def Commit(self) -> None:
    """Commits the active transaction.

    Raises:
      RuntimeError: If the service is not connected.
      pyodbc.Error: If the transaction cannot be committed.
    """
    self.GetConnection().commit()

  #
  def Rollback(self) -> None:
    """Rolls back the active transaction.

    Raises:
      RuntimeError: If the service is not connected.
      pyodbc.Error: If the transaction cannot be rolled back.
    """
    self.GetConnection().rollback()
