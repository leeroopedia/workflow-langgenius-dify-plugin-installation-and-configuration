#!/usr/bin/env python3
"""Manage installed plugins: list, uninstall, upgrade, and monitor tasks.

Usage:
    # List installed plugins
    python scripts/manage_plugins.py list

    # Uninstall a plugin
    python scripts/manage_plugins.py uninstall --id <installation_id>

    # Upgrade a plugin from marketplace
    python scripts/manage_plugins.py upgrade \\
        --current langgenius/google_search:0.1.0 \\
        --new langgenius/google_search:0.2.0

    # List running tasks
    python scripts/manage_plugins.py tasks

    # View available tools
    python scripts/manage_plugins.py tools
"""

import argparse
import logging
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dify_plugin_manager.api.client import DifyClient
from dify_plugin_manager.api.plugins import PluginClient
from dify_plugin_manager.api.tools import ToolClient
from dify_plugin_manager.utils.config import load_config

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def _get_clients(args: argparse.Namespace) -> tuple[PluginClient, ToolClient]:
    """Create authenticated clients from arguments and config."""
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

    client = DifyClient(base_url=base_url, api_key=api_key)
    return PluginClient(client), ToolClient(client)


def cmd_list(args: argparse.Namespace) -> None:
    """List all installed plugins."""
    plugin_client, _ = _get_clients(args)
    plugins = plugin_client.list_installed()

    print(f"\n{'='*60}")
    print(f"  Installed Plugins ({len(plugins)})")
    print(f"{'='*60}\n")

    if not plugins:
        print("  No plugins installed.\n")
        return

    for i, p in enumerate(plugins, 1):
        status = "enabled" if p.enabled else "disabled"
        print(f"  {i}. {p.name} (v{p.version}) [{status}]")
        print(f"     ID: {p.plugin_id}")
        print(f"     Installation ID: {p.installation_id}")
        print()


def cmd_uninstall(args: argparse.Namespace) -> None:
    """Uninstall a plugin by installation ID."""
    plugin_client, _ = _get_clients(args)
    logger.info("Uninstalling plugin: %s", args.id)
    result = plugin_client.uninstall(args.id)
    logger.info("Uninstall result: %s", result)


def cmd_upgrade(args: argparse.Namespace) -> None:
    """Upgrade a plugin from marketplace."""
    plugin_client, _ = _get_clients(args)
    logger.info("Upgrading %s -> %s", args.current, args.new)
    result = plugin_client.upgrade_from_marketplace(args.current, args.new)
    if result.all_installed:
        logger.info("Upgrade completed immediately.")
    elif result.task_id:
        logger.info("Upgrade task started: %s", result.task_id)
        if not args.no_wait:
            task = plugin_client.wait_for_task(result.task_id)
            logger.info("Upgrade finished: %s", task.status.value)


def cmd_tasks(args: argparse.Namespace) -> None:
    """List plugin installation/upgrade tasks."""
    plugin_client, _ = _get_clients(args)
    tasks = plugin_client.list_tasks()

    print(f"\n{'='*60}")
    print(f"  Plugin Tasks ({len(tasks)})")
    print(f"{'='*60}\n")

    if not tasks:
        print("  No active tasks.\n")
        return

    for t in tasks:
        print(f"  Task {t.id}: {t.status.value}")
        print(f"    Plugin: {t.plugin_id}")
        if t.message:
            print(f"    Message: {t.message}")
        print()


def cmd_tools(args: argparse.Namespace) -> None:
    """List all available tool providers and tools."""
    _, tool_client = _get_clients(args)
    providers = tool_client.list_providers()

    print(f"\n{'='*60}")
    print(f"  Tool Providers ({len(providers)})")
    print(f"{'='*60}\n")

    if not providers:
        print("  No tool providers available.\n")
        return

    for p in providers:
        auth = " [authorized]" if p.is_team_authorization else ""
        print(f"  - {p.name} ({p.type}){auth}")
        if p.description:
            desc = p.description[:70] + ("..." if len(p.description) > 70 else "")
            print(f"    {desc}")
    print()


def cmd_preferences(args: argparse.Namespace) -> None:
    """View current plugin preferences."""
    plugin_client, _ = _get_clients(args)
    prefs = plugin_client.get_preferences()
    print(f"\n{'='*60}")
    print(f"  Plugin Preferences")
    print(f"{'='*60}\n")
    for key, value in prefs.items():
        print(f"  {key}: {value}")
    print()


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--config", type=str, default=None, help="Config file path")
    parser.add_argument("--base-url", type=str, default=None, help="Dify API base URL")
    parser.add_argument("--api-key", type=str, default=None, help="Dify API key")
    parser.add_argument("--no-wait", action="store_true", help="Don't wait for tasks")

    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list", help="List installed plugins")

    uninstall_parser = subparsers.add_parser("uninstall", help="Uninstall a plugin")
    uninstall_parser.add_argument("--id", required=True, help="Plugin installation ID")

    upgrade_parser = subparsers.add_parser("upgrade", help="Upgrade a plugin")
    upgrade_parser.add_argument("--current", required=True, help="Current plugin identifier")
    upgrade_parser.add_argument("--new", required=True, help="New plugin identifier")

    subparsers.add_parser("tasks", help="List active tasks")
    subparsers.add_parser("tools", help="List tool providers")
    subparsers.add_parser("preferences", help="View plugin preferences")

    args = parser.parse_args()

    commands = {
        "list": cmd_list,
        "uninstall": cmd_uninstall,
        "upgrade": cmd_upgrade,
        "tasks": cmd_tasks,
        "tools": cmd_tools,
        "preferences": cmd_preferences,
    }

    cmd_fn = commands.get(args.command)
    if cmd_fn:
        cmd_fn(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
