"""Client for Dify tool provider API endpoints.

Mirrors web/service/tools.ts and web/service/use-tools.ts — covers
listing tool providers, managing credentials, and querying available
tools for workflow and agent integration.
"""

from __future__ import annotations

import logging
from typing import Any

from ..models.plugin import ToolCollection, ToolWithProvider
from .client import DifyClient

logger = logging.getLogger(__name__)


class ToolClient:
    """High-level client for Dify tool provider operations.

    Args:
        client: An authenticated DifyClient instance.
    """

    def __init__(self, client: DifyClient) -> None:
        self._client = client

    # ── Tool Providers ───────────────────────────────────────────────

    def list_providers(self) -> list[ToolCollection]:
        """List all tool providers in the workspace.

        Corresponds to ``GET /workspaces/current/tool-providers``.

        Returns:
            List of ToolCollection objects.
        """
        logger.info("Listing tool providers")
        data = self._client.get("/workspaces/current/tool-providers")
        if isinstance(data, list):
            return [ToolCollection.from_dict(c) for c in data]
        return []

    def get_provider_detail(self, provider_name: str) -> ToolCollection:
        """Get detailed info about a tool provider.

        Corresponds to ``GET /workspaces/current/tool-provider/{name}/info``.

        Args:
            provider_name: Provider identifier.

        Returns:
            ToolCollection with full details.
        """
        logger.info("Fetching provider detail: %s", provider_name)
        data = self._client.get(
            f"/workspaces/current/tool-provider/{provider_name}/info"
        )
        return ToolCollection.from_dict(data)

    # ── Tool Listing by Type ─────────────────────────────────────────

    def list_builtin_tools(self) -> list[ToolWithProvider]:
        """List all built-in tools.

        Returns:
            List of ToolWithProvider objects.
        """
        logger.info("Listing built-in tools")
        data = self._client.get("/workspaces/current/tools/builtin")
        if isinstance(data, list):
            return [ToolWithProvider.from_dict(t) for t in data]
        return []

    def list_custom_tools(self) -> list[ToolWithProvider]:
        """List all custom (API-defined) tools.

        Returns:
            List of ToolWithProvider objects.
        """
        logger.info("Listing custom tools")
        data = self._client.get("/workspaces/current/tools/api")
        if isinstance(data, list):
            return [ToolWithProvider.from_dict(t) for t in data]
        return []

    def list_workflow_tools(self) -> list[ToolWithProvider]:
        """List all workflow-based tools.

        Returns:
            List of ToolWithProvider objects.
        """
        logger.info("Listing workflow tools")
        data = self._client.get("/workspaces/current/tools/workflow")
        if isinstance(data, list):
            return [ToolWithProvider.from_dict(t) for t in data]
        return []

    def list_mcp_tools(self) -> list[ToolWithProvider]:
        """List all MCP (Model Context Protocol) tools.

        Returns:
            List of ToolWithProvider objects.
        """
        logger.info("Listing MCP tools")
        data = self._client.get("/workspaces/current/tools/mcp")
        if isinstance(data, list):
            return [ToolWithProvider.from_dict(t) for t in data]
        return []

    # ── Provider Tools ───────────────────────────────────────────────

    def list_provider_tools(self, provider_name: str) -> list[dict[str, Any]]:
        """List tools provided by a specific built-in provider.

        Args:
            provider_name: Provider identifier.

        Returns:
            List of tool dictionaries.
        """
        logger.info("Listing tools for provider: %s", provider_name)
        data = self._client.get(
            f"/workspaces/current/tool-provider/builtin/{provider_name}/tools"
        )
        return data if isinstance(data, list) else []

    # ── Credentials ──────────────────────────────────────────────────

    def get_credential_schema(self, provider_name: str) -> list[dict[str, Any]]:
        """Get the credential schema for a built-in tool provider.

        Args:
            provider_name: Provider identifier.

        Returns:
            List of credential field schema dicts.
        """
        logger.info("Fetching credential schema for: %s", provider_name)
        data = self._client.get(
            f"/workspaces/current/tool-provider/builtin/{provider_name}/credentials_schema"
        )
        return data if isinstance(data, list) else []

    def update_credentials(
        self,
        provider_name: str,
        credentials: dict[str, Any],
    ) -> dict[str, Any]:
        """Update credentials for a built-in tool provider.

        Corresponds to ``POST /workspaces/current/tool-provider/builtin/{name}/update``.

        Args:
            provider_name: Provider identifier.
            credentials: Key-value credential map.

        Returns:
            API response dict.
        """
        logger.info("Updating credentials for provider: %s", provider_name)
        return self._client.post(
            f"/workspaces/current/tool-provider/builtin/{provider_name}/update",
            body={"credentials": credentials},
        )

    def remove_credentials(self, provider_name: str) -> dict[str, Any]:
        """Remove credentials for a built-in tool provider.

        Args:
            provider_name: Provider identifier.

        Returns:
            API response dict.
        """
        logger.info("Removing credentials for provider: %s", provider_name)
        return self._client.post(
            f"/workspaces/current/tool-provider/builtin/{provider_name}/delete",
            body={},
        )
