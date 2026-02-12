"""Client for the Dify Marketplace API.

Wraps the marketplace endpoints used for browsing, searching, and
discovering plugins (mirrors web/contract/marketplace.ts contracts).
"""

from __future__ import annotations

import logging
from typing import Any

import requests

from ..models.plugin import Plugin, PluginSearchParams

logger = logging.getLogger(__name__)


class MarketplaceClient:
    """Client for the Dify Marketplace REST API.

    Args:
        marketplace_url: Base URL of the marketplace API
            (default: ``https://marketplace.dify.ai/api/v1``).
        timeout: Request timeout in seconds.
    """

    def __init__(
        self,
        marketplace_url: str = "https://marketplace.dify.ai/api/v1",
        timeout: int = 30,
    ) -> None:
        self.base_url = marketplace_url.rstrip("/")
        self.timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({"Content-Type": "application/json"})

    def list_collections(
        self,
        page: int = 1,
        page_size: int = 20,
    ) -> list[dict[str, Any]]:
        """Fetch marketplace collections.

        Corresponds to ``GET /collections`` (collectionsContract).

        Args:
            page: Page number (1-indexed).
            page_size: Number of items per page.

        Returns:
            List of collection dictionaries.
        """
        url = f"{self.base_url}/collections"
        params = {"page": page, "page_size": page_size}
        logger.info("Fetching marketplace collections page=%d", page)
        response = self._session.get(url, params=params, timeout=self.timeout)
        response.raise_for_status()
        data = response.json()
        return data.get("data", {}).get("collections", [])

    def list_collection_plugins(
        self,
        collection_id: str,
        limit: int = 15,
    ) -> list[Plugin]:
        """Fetch plugins within a specific collection.

        Corresponds to ``POST /collections/{collectionId}/plugins``
        (collectionPluginsContract).

        Args:
            collection_id: Collection identifier.
            limit: Maximum number of plugins to return.

        Returns:
            List of Plugin objects.
        """
        url = f"{self.base_url}/collections/{collection_id}/plugins"
        logger.info("Fetching plugins for collection=%s", collection_id)
        response = self._session.post(
            url, json={"limit": limit}, timeout=self.timeout
        )
        response.raise_for_status()
        data = response.json()
        plugins_raw = data.get("data", {}).get("plugins", [])
        return [Plugin.from_dict(p) for p in plugins_raw]

    def search_plugins(self, params: PluginSearchParams) -> list[Plugin]:
        """Search for plugins or bundles in the marketplace.

        Corresponds to ``POST /{kind}/search/advanced``
        (searchAdvancedContract).

        Args:
            params: Search parameters including query, category, sort, and pagination.

        Returns:
            List of Plugin objects matching the search criteria.
        """
        kind = "bundles" if params.plugin_type == "bundles" else "plugins"
        url = f"{self.base_url}/{kind}/search/advanced"
        body = params.to_dict()
        logger.info("Searching %s query=%r category=%r", kind, params.query, params.category)
        response = self._session.post(url, json=body, timeout=self.timeout)
        response.raise_for_status()
        data = response.json()
        plugins_raw = data.get("data", {}).get("plugins", [])
        return [Plugin.from_dict(p) for p in plugins_raw]

    def get_plugin_info(self, org: str, name: str) -> dict[str, Any]:
        """Get detailed plugin information from the marketplace.

        Args:
            org: Organization/author name.
            name: Plugin name.

        Returns:
            Raw plugin information dictionary.
        """
        url = f"{self.base_url}/plugins/{org}/{name}"
        logger.info("Fetching plugin info: %s/%s", org, name)
        response = self._session.get(url, timeout=self.timeout)
        response.raise_for_status()
        return response.json().get("data", {})

    def get_plugin_versions(
        self,
        plugin_id: str,
        page: int = 1,
        page_size: int = 100,
    ) -> list[dict[str, Any]]:
        """List available versions for a plugin.

        Args:
            plugin_id: Plugin identifier (e.g. ``org/name``).
            page: Page number.
            page_size: Items per page.

        Returns:
            List of version info dictionaries.
        """
        url = f"{self.base_url}/plugins/{plugin_id}/versions"
        params = {"page": page, "page_size": page_size}
        logger.info("Fetching versions for plugin=%s", plugin_id)
        response = self._session.get(url, params=params, timeout=self.timeout)
        response.raise_for_status()
        data = response.json()
        return data.get("data", {}).get("versions", [])
