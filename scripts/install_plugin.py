#!/usr/bin/env python3
"""Install a plugin into a Dify workspace.

Supports installation from the Dify Marketplace, GitHub, or a local file.

Usage:
    # Install from marketplace
    python scripts/install_plugin.py marketplace langgenius/google_search:0.1.0

    # Install from GitHub
    python scripts/install_plugin.py github \\
        --repo https://github.com/langgenius/dify-plugin-google-search \\
        --version 0.1.0 \\
        --package google_search.difypkg

    # Install from local file
    python scripts/install_plugin.py local ./my-plugin.difypkg

    # With custom Dify instance
    python scripts/install_plugin.py marketplace langgenius/google_search:0.1.0 \\
        --base-url http://my-dify-instance/console/api
"""

import argparse
import logging
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dify_plugin_manager.api.client import DifyClient
from dify_plugin_manager.api.plugins import PluginClient
from dify_plugin_manager.utils.config import load_config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--config", type=str, default=None,
        help="Path to YAML configuration file",
    )
    parser.add_argument(
        "--base-url", type=str, default=None,
        help="Dify API base URL (overrides config and DIFY_BASE_URL env var)",
    )
    parser.add_argument(
        "--api-key", type=str, default=None,
        help="Dify API key (default: DIFY_API_KEY env var)",
    )
    parser.add_argument(
        "--no-wait", action="store_true",
        help="Do not wait for installation to complete",
    )

    subparsers = parser.add_subparsers(dest="source", required=True)

    # Marketplace subcommand
    mp_parser = subparsers.add_parser("marketplace", help="Install from Dify Marketplace")
    mp_parser.add_argument(
        "identifier",
        help="Plugin unique identifier (e.g. langgenius/google_search:0.1.0)",
    )

    # GitHub subcommand
    gh_parser = subparsers.add_parser("github", help="Install from GitHub release")
    gh_parser.add_argument("--repo", required=True, help="GitHub repository URL")
    gh_parser.add_argument("--version", required=True, help="Release version tag")
    gh_parser.add_argument("--package", required=True, help="Package filename")

    # Local subcommand
    local_parser = subparsers.add_parser("local", help="Install from local file")
    local_parser.add_argument("file", help="Path to .difypkg file")
    local_parser.add_argument(
        "--bundle", action="store_true",
        help="File is a bundle package",
    )

    args = parser.parse_args()

    config = load_config(args.config)

    base_url = (
        args.base_url
        or os.environ.get("DIFY_BASE_URL")
        or config.get("dify", {}).get("base_url", "http://localhost/console/api")
    )
    api_key = args.api_key or os.environ.get("DIFY_API_KEY", "")
    if not api_key:
        logger.error("API key is required. Set DIFY_API_KEY or use --api-key.")
        sys.exit(1)

    install_config = config.get("install", {})
    timeout = install_config.get("timeout", 120)
    poll_interval = install_config.get("poll_interval", 5)

    client = DifyClient(base_url=base_url, api_key=api_key)
    plugin_client = PluginClient(client)

    if args.source == "marketplace":
        logger.info("Installing from marketplace: %s", args.identifier)
        result = plugin_client.install_from_marketplace(args.identifier)

    elif args.source == "github":
        logger.info("Uploading from GitHub: %s@%s", args.repo, args.version)
        unique_id = plugin_client.upload_from_github(
            repo=args.repo, version=args.version, package=args.package
        )
        logger.info("Got unique identifier: %s", unique_id)
        result = plugin_client.install_from_github(
            repo=args.repo,
            version=args.version,
            package=args.package,
            unique_identifier=unique_id,
        )

    elif args.source == "local":
        logger.info("Installing from local file: %s", args.file)
        result = plugin_client.install_from_local(
            file_path=args.file, is_bundle=args.bundle
        )

    else:
        logger.error("Unknown source: %s", args.source)
        sys.exit(1)

    if result.all_installed:
        logger.info("Plugin installed successfully (no async task needed).")
        return

    if result.task_id and not args.no_wait:
        logger.info("Installation task started: %s", result.task_id)
        task = plugin_client.wait_for_task(
            result.task_id,
            poll_interval=poll_interval,
            timeout=timeout,
        )
        if task.status.value == "success":
            logger.info("Plugin installed successfully!")
        else:
            logger.error("Installation failed: %s", task.message)
            sys.exit(1)
    elif result.task_id:
        logger.info("Installation task started: %s (not waiting)", result.task_id)
    else:
        logger.info("Installation request submitted.")


if __name__ == "__main__":
    main()
