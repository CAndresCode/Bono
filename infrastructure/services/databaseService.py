#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Manages database connections and parameterized SQL script execution.
#=======================================================================================================================
from pathlib import Path
from dataclasses import astuple, fields, is_dataclass
from collections.abc import Callable, Sequence

import pyodbc

# Domain
from domain.configuration.databaseConfig import DatabaseConfig

# Infrastructure
from infrastructure.enums.storedProcedure import StoredProcedure
from infrastructure.models.sqlConnectionString import SqlConnectionString
from infrastructure.models.tableTypes.tableParameter import TableParameter
from infrastructure.models.tableTypes.tableTypeCatalog import TableTypeCatalog
from infrastructure.models.databaseParameterTypes import (
  DatabaseParameter,
  DatabaseScalar,
  DriverParameter,
  DatabaseRows
)

class DatabaseService:
  """Provides reusable database connection and execution operations."""

  #
  def __init__(self, config: DatabaseConfig) -> None:
    """Initializes the database service.

    Args:
      config (DatabaseConfig): Database connection settings.
    """
    self.config                                  = config
    self.connection: pyodbc.Connection | None    = None
    self.scriptsPath                             = Path(config.scriptsPath)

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
      raise RuntimeError("Database is not connected")

    return self.connection

  #
  def Execute(
    self,
    procedure:      StoredProcedure,
    parameters:     Sequence[DatabaseParameter] | object = (),
    validateResult: Callable[[DatabaseRows], None] | None = None
  ) -> DatabaseRows:
    """Executes a parameterized SQL script in a transaction and returns its result rows.

    Args:
      procedure (StoredProcedure): Registered stored procedure to execute.
      parameters (Sequence[DatabaseParameter] | object): Scalar parameters or a typed parameter dataclass.
      validateResult (Callable | None): Optional result validation before commit.

    Returns:
      tuple[tuple[object, ...], ...]: Rows from the first tabular result, or an empty tuple.

    Raises:
      TypeError: If the procedure is not a StoredProcedure member.
      OSError: If the SQL script cannot be read.
      RuntimeError: If the service is not connected.
      pyodbc.Error: If database execution, result retrieval or transaction management fails.
      Exception: If the supplied result validator rejects the result.
    """
    #
    connection = self.GetConnection()
    try:
      sql    = self.LoadScript(procedure)
      cursor = connection.cursor()

      #
      try:
        #
        driverParameters = tuple(
          self.SerializeParameter(parameter)
          for parameter in self.GetParameters(parameters)
        )
        cursor.execute(sql, driverParameters)
        rows: DatabaseRows = ()
        hasResult = False

        #
        while True:

          #
          if cursor.description is not None:
            currentRows = tuple(tuple(row) for row in cursor.fetchall())

            #
            if not hasResult:
              rows      = currentRows
              hasResult = True

          #
          if not cursor.nextset():
            break
      finally:
        cursor.close()

      #
      if validateResult is not None:
        validateResult(rows)

      self.Commit()
      return rows
    except BaseException:
      self.Rollback()
      raise

  #
  def ExecuteMany(self, procedure: StoredProcedure, parameters: Sequence[Sequence[DatabaseParameter]]) -> None:
    """Executes all parameter sets in a single transaction.

    Args:
      procedure (StoredProcedure): Registered stored procedure to execute.
      parameters (Sequence[Sequence[DatabaseParameter]]): Parameter sets to execute.

    Raises:
      TypeError: If the procedure is not a StoredProcedure member.
      OSError: If the SQL script cannot be read.
      RuntimeError: If the service is not connected.
      pyodbc.Error: If database execution fails.
    """
    #
    connection = self.GetConnection()
    try:
      sql    = self.LoadScript(procedure)
      cursor = connection.cursor()

      #
      try:
        cursor.executemany(sql, [tuple(self.SerializeParameter(parameter) for parameter in row) for row in parameters])
      finally:
        cursor.close()

      self.Commit()
    except BaseException:
      self.Rollback()
      raise

  #
  def GetParameters(self, parameters: object) -> Sequence[DatabaseParameter]:
    """Extracts values from a typed parameter model or scalar sequence.

    Args:
      parameters (object): Procedure parameters at the driver boundary.

    Returns:
      Sequence[DatabaseParameter]: Values in their declared order.

    Raises:
      TypeError: If the supplied argument container is unsupported.
    """

    #
    if is_dataclass(parameters) and not isinstance(parameters, type):
      return tuple(getattr(parameters, field.name) for field in fields(parameters))

    #
    if isinstance(parameters, Sequence) and not isinstance(parameters, (str, bytes)):
      return parameters

    raise TypeError("Expected a typed parameter model or parameter sequence")

  #
  def SerializeParameter(self, parameter: DatabaseParameter) -> DriverParameter:
    """Converts typed parameters to the database driver representation.

    Args:
      parameter (DatabaseParameter): Scalar or typed table parameter.

    Returns:
      DriverParameter: Driver-compatible parameter.

    Raises:
      TypeError: If the table definition or row model is not supported.
    """

    #
    if isinstance(parameter, TableParameter):
      definition = parameter.definition

      #
      if not TableTypeCatalog.Contains(definition):
        raise TypeError("Unregistered table type definition")

      #
      rows: list[str | tuple[object, ...]] = [definition.name, definition.schema]
      for row in parameter.rows:

        #
        if not is_dataclass(row) or isinstance(row, type):
          raise TypeError("Expected a dataclass row")

        rows.append(astuple(row))

      return rows

    #
    if parameter is None or isinstance(parameter, (str, bytes, bool, int, float)):
      return parameter

    raise TypeError("Unsupported database parameter")

  #
  def LoadScript(self, procedure: StoredProcedure) -> str:
    """Loads the execution script associated with a registered procedure.

    Args:
      procedure (StoredProcedure): Stored procedure identifier.

    Returns:
      str: SQL execution script.

    Raises:
      TypeError: If the identifier is not a StoredProcedure member.
      ValueError: If the scripts directory is not configured.
      OSError: If the execution script cannot be read.
    """

    #
    if not isinstance(procedure, StoredProcedure):
      raise TypeError("Expected a StoredProcedure member")

    #
    if not self.config.scriptsPath:
      raise ValueError("Database scriptsPath is not configured")

    return (self.scriptsPath / procedure.value).read_text(encoding="utf-8")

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
