#=======================================================================================================================
# Autor: Camilo Andrés Pérez Cubillos
# Created: 2026-12-17
# Purpose: Verifies the daily logging lifecycle and error tracebacks.
#=======================================================================================================================
import json
import logging
import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

# Infrastructure
from infrastructure.logging.loggingLifecycle import LoggingLifecycle

class TestLoggingLifecycle(unittest.TestCase):
  """Verifies the actual daily file handler without a database."""

  #
  def test_daily_log(self) -> None:
    """Writes startup, processing, exception and shutdown records."""

    #
    with TemporaryDirectory() as directory:
      configPath = Path(__file__).resolve().parents[1] / "app.config.json"
      settings = json.loads(configPath.read_text(encoding="utf-8"))
      config = settings["logging"]
      config["handlers"]["daily"]["path"] = directory

      #
      with LoggingLifecycle(config):
        logger = logging.getLogger(settings["diagnostics"]["loggerName"])
        logger.info("Bono started")
        logger.debug("DiscoverStints start")

        #
        try:
          raise ValueError("test failure")
        except ValueError:
          logger.exception("DiscoverStints failed")
        logger.info("Bono stopped")

      path = Path(directory) / f"Bono_{date.today():%Y-%m-%d}.log"
      content = path.read_text(encoding="utf-8")
      self.assertIn("Bono started", content)
      self.assertIn("DiscoverStints start", content)
      self.assertIn("ValueError: test failure", content)
      self.assertIn("Bono stopped", content)
      self.assertTrue(content.endswith("--\n\n"))
