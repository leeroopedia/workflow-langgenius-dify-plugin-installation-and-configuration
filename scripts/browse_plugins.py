#!/usr/bin/env python3
"""Browse and search for plugins in the Dify Marketplace.

Usage:
    python scripts/browse_plugins.py
    python scripts/browse_plugins.py --query "google search"
    python scripts/browse_plugins.py --category tool --sort newest
    python scripts/browse_plugins.py --collections
    python scripts/browse_plugins.py --config config/default.yaml
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dify_plugin_manager.api.marketplace import MarketplaceClient
from dify_plugin_manager.models.plugin import PluginSearchParams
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
        "--query", "-q", type=str, default="",
        help="Search query string",
    )
    parser.add_argument(
        "--category", "-c", type=str, default="",
        help="Filter by category (tool, model, extension, agent_strategy)",
    )
    parser.add_argument(
        "--sort", type=str, default="popular",
        choices=["popular", "newest", "name"],
        help="Sort results by (default: popular)",
    )
    parser.add_argument(
        "--page-size", type=int, default=20,
        help="Number of results per page (default: 20)",
    )
    parser.add_argument(
        "--collections", action="store_true",
        help="List marketplace collections instead of searching",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    marketplace_url = config.get("dify", {}).get(
        "marketplace_url", "https://marketplace.dify.ai/api/v1"
    )

    client = MarketplaceClient(marketplace_url=marketplace_url)

    if args.collections:
        logger.info("Fetching marketplace collections...")
        collections = client.list_collections()
        print(f"\n{'='*60}")
        print(f"  Marketplace Collections ({len(collections)} found)")
        print(f"{'='*60}")
        for coll in collections:
            name = coll.get("name", "Unknown")
            label = coll.get("label", {})
            desc = label.get("en_US", name) if isinstance(label, dict) else name
            print(f"  - {desc} (id: {coll.get('id', 'N/A')})")
        print()
        return

    search_params = PluginSearchParams(
        query=args.query,
        category=args.category,
        sort_by=args.sort,
        page_size=args.page_size,
    )

    logger.info("Searching plugins...")
    plugins = client.search_plugins(search_params)

    print(f"\n{'='*60}")
    print(f"  Plugin Search Results ({len(plugins)} found)")
    if args.query:
        print(f"  Query: {args.query!r}")
    if args.category:
        print(f"  Category: {args.category}")
    print(f"{'='*60}\n")

    if not plugins:
        print("  No plugins found matching your criteria.\n")
        return

    for i, plugin in enumerate(plugins, 1):
        print(f"  {i}. {plugin.name}")
        if plugin.org:
            print(f"     Author: {plugin.org}")
        if plugin.description:
            desc = plugin.description[:80] + ("..." if len(plugin.description) > 80 else "")
            print(f"     Description: {desc}")
        if plugin.version:
            print(f"     Version: {plugin.version}")
        if plugin.category:
            print(f"     Category: {plugin.category}")
        print(f"     ID: {plugin.unique_identifier}")
        print()


if __name__ == "__main__":
    main()
