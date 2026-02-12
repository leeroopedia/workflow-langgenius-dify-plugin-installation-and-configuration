"""Configuration loader for the Dify Plugin Manager.

Reads YAML configuration files and merges with environment variables.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

import yaml

logger = logging.getLogger(__name__)

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parents[3] / "config" / "default.yaml"


def load_config(config_path: str | Path | None = None) -> dict[str, Any]:
    """Load configuration from a YAML file with environment variable overrides.

    Loads the default configuration, then overlays a user-provided config
    file (if any), then applies environment variable overrides.

    Environment variable mapping:
        - ``DIFY_BASE_URL`` -> ``dify.base_url``
        - ``DIFY_API_KEY``  -> (used directly by scripts, not stored in config)
        - ``DIFY_MARKETPLACE_URL`` -> ``dify.marketplace_url``

    Args:
        config_path: Optional path to a YAML configuration file.
            If not provided, only the default config is loaded.

    Returns:
        Merged configuration dictionary.
    """
    config = _load_yaml(DEFAULT_CONFIG_PATH)

    if config_path:
        user_config = _load_yaml(Path(config_path))
        config = _deep_merge(config, user_config)

    # Environment variable overrides
    env_base_url = os.environ.get("DIFY_BASE_URL")
    if env_base_url:
        config.setdefault("dify", {})["base_url"] = env_base_url

    env_marketplace_url = os.environ.get("DIFY_MARKETPLACE_URL")
    if env_marketplace_url:
        config.setdefault("dify", {})["marketplace_url"] = env_marketplace_url

    return config


def _load_yaml(path: Path) -> dict[str, Any]:
    """Load a YAML file, returning empty dict if missing."""
    if not path.exists():
        logger.debug("Config file not found: %s", path)
        return {}
    with open(path) as f:
        data = yaml.safe_load(f)
    return data if isinstance(data, dict) else {}


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    """Recursively merge override into base, preferring override values."""
    result = base.copy()
    for key, value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = _deep_merge(result[key], value)
        else:
            result[key] = value
    return result
