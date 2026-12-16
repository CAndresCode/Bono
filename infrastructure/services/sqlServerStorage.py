#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-16
# Purpose: Transfers binary batches to SQL Server using Windows PowerShell and SqlClient.
#=======================================================================================================================
import base64
import json
import subprocess
from pathlib import Path

from domain.configuration.databaseConfig import DatabaseConfig
from domain.models.rawSample import RawSample


class SqlServerStorage:
  """Persists batches using Windows-integrated SQL authentication."""

  #
  def __init__(self, config: DatabaseConfig) -> None:
    """Receives database connection settings."""
    self.config = config

  #
  def Persist(self, batch: tuple[RawSample, ...]) -> int:
    """Sends one batch to the transactional SQL Server adapter.

    Returns:
      Number of newly inserted samples.
    """
    script = Path(__file__).with_name("persistRaw.ps1")
    request = {
      "server": self.config.server,
      "database": self.config.database,
      "timeoutSeconds": self.config.timeoutSeconds,
      "samples": [
        {
          "stintId": sample.stintId,
          "stintPath": sample.stintPath,
          "sampleIndex": sample.sampleIndex,
          "fileName": sample.fileName,
          "payload": base64.b64encode(sample.payload).decode("ascii")
        }
        for sample in batch
      ]
    }
    result = subprocess.run(
      ["powershell.exe", "-NoProfile", "-NonInteractive", "-File", str(script)],
      input=json.dumps(request, ensure_ascii=True),
      capture_output=True,
      text=True,
      timeout=self.config.timeoutSeconds * 3,
      check=False
    )

    #
    if result.returncode != 0:
      raise RuntimeError(f"SQL Server persistence failed: {result.stderr.strip()}")

    inserted = int(result.stdout.strip())

    #
    if not 0 <= inserted <= len(batch):
      raise ValueError("Unexpected SQL Server insertion count")

    return inserted
