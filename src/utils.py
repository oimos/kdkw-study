import logging
from typing import Any, Dict

import yaml

def load_config(path: str) -> Dict[str, Any]:
  with open(path, "r", encoding="utf-8") as f:
    return yaml.safe_load(f) or {}


def setup_logging(config: Dict[str, Any]) -> logging.Logger:
  log_cfg = config.get("logging", {})
  level_name = log_cfg.get("level", "INFO").upper()
  fmt = log_cfg.get("format", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")

  logging.basicConfig(level=getattr(logging, level_name, logging.INFO), format=fmt)
  return logging.getLogger("book_tagger")
