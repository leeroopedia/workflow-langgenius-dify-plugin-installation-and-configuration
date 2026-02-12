"""Tests for configuration loading."""

import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dify_plugin_manager.utils.config import load_config


def test_load_default_config() -> None:
    config = load_config()
    assert "dify" in config
    assert "base_url" in config["dify"]
    assert "marketplace_url" in config["dify"]


def test_load_custom_config() -> None:
    with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
        f.write("dify:\n  base_url: http://custom:5000\n")
        f.flush()
        config = load_config(f.name)
    assert config["dify"]["base_url"] == "http://custom:5000"
    # marketplace_url should still come from default
    assert "marketplace_url" in config["dify"]
    os.unlink(f.name)


def test_env_var_override() -> None:
    os.environ["DIFY_BASE_URL"] = "http://env-override:9999"
    try:
        config = load_config()
        assert config["dify"]["base_url"] == "http://env-override:9999"
    finally:
        del os.environ["DIFY_BASE_URL"]


def test_missing_config_file() -> None:
    config = load_config("/nonexistent/path.yaml")
    # Should fall back to defaults
    assert "dify" in config


if __name__ == "__main__":
    test_load_default_config()
    test_load_custom_config()
    test_env_var_override()
    test_missing_config_file()
    print("All config tests passed!")
