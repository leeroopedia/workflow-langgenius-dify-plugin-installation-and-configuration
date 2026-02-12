"""Credential management for plugin authentication.

Mirrors the hooks in web/service/use-plugins-auth.ts: fetching
credential info, adding/updating/deleting credentials, and
initiating OAuth flows.
"""

from __future__ import annotations

import logging
from typing import Any

from ..api.client import DifyClient

logger = logging.getLogger(__name__)


class CredentialManager:
    """Manages plugin credential operations against the Dify API.

    Args:
        client: An authenticated DifyClient instance.
    """

    def __init__(self, client: DifyClient) -> None:
        self._client = client

    def get_credential_info(self, endpoint_url: str) -> dict[str, Any]:
        """Fetch credential information for a plugin.

        Corresponds to ``useGetPluginCredentialInfo``.

        Args:
            endpoint_url: The credential info endpoint URL
                (e.g. ``/auth/plugin/tool/{provider}``).

        Returns:
            Dict with keys: ``allow_custom_token``, ``supported_credential_types``,
            ``credentials``, ``is_oauth_custom_client_enabled``.
        """
        logger.info("Fetching credential info from: %s", endpoint_url)
        return self._client.get(endpoint_url)

    def add_credential(
        self,
        endpoint_url: str,
        credentials: dict[str, Any],
        credential_type: str,
        name: str = "",
    ) -> dict[str, Any]:
        """Add a new credential for a plugin.

        Corresponds to ``useAddPluginCredential``.

        Args:
            endpoint_url: The credential add endpoint URL.
            credentials: Key-value credential data (e.g. API keys).
            credential_type: Credential type identifier.
            name: Optional display name for this credential.

        Returns:
            API response dict.
        """
        logger.info("Adding credential type=%s to %s", credential_type, endpoint_url)
        body: dict[str, Any] = {
            "credentials": credentials,
            "type": credential_type,
        }
        if name:
            body["name"] = name
        return self._client.post(endpoint_url, body=body)

    def update_credential(
        self,
        endpoint_url: str,
        credential_id: str,
        credentials: dict[str, Any] | None = None,
        name: str | None = None,
    ) -> dict[str, Any]:
        """Update an existing credential.

        Corresponds to ``useUpdatePluginCredential``.

        Args:
            endpoint_url: The credential update endpoint URL.
            credential_id: ID of the credential to update.
            credentials: Optional new credential values.
            name: Optional new display name.

        Returns:
            API response dict.
        """
        logger.info("Updating credential %s at %s", credential_id, endpoint_url)
        body: dict[str, Any] = {"credential_id": credential_id}
        if credentials is not None:
            body["credentials"] = credentials
        if name is not None:
            body["name"] = name
        return self._client.post(endpoint_url, body=body)

    def delete_credential(
        self,
        endpoint_url: str,
        credential_id: str,
    ) -> dict[str, Any]:
        """Delete a credential.

        Corresponds to ``useDeletePluginCredential``.

        Args:
            endpoint_url: The credential delete endpoint URL.
            credential_id: ID of the credential to remove.

        Returns:
            API response dict.
        """
        logger.info("Deleting credential %s at %s", credential_id, endpoint_url)
        return self._client.post(endpoint_url, body={"credential_id": credential_id})

    def get_credential_schema(self, endpoint_url: str) -> list[dict[str, Any]]:
        """Fetch the form schema for a plugin's credentials.

        Corresponds to ``useGetPluginCredentialSchema``.

        Args:
            endpoint_url: The credential schema endpoint URL.

        Returns:
            List of form field schema dicts.
        """
        logger.info("Fetching credential schema from: %s", endpoint_url)
        data = self._client.get(endpoint_url)
        return data if isinstance(data, list) else []

    def get_oauth_url(self, endpoint_url: str) -> dict[str, str]:
        """Get an OAuth authorization URL for a plugin.

        Corresponds to ``useGetPluginOAuthUrl``.

        Args:
            endpoint_url: The OAuth URL endpoint.

        Returns:
            Dict with ``authorization_url``, ``state``, and ``context_id``.
        """
        logger.info("Getting OAuth URL from: %s", endpoint_url)
        return self._client.get(endpoint_url)

    def set_default_credential(
        self,
        endpoint_url: str,
        credential_id: str,
    ) -> dict[str, Any]:
        """Set a credential as the default for a plugin.

        Corresponds to ``useSetPluginDefaultCredential``.

        Args:
            endpoint_url: The set-default endpoint URL.
            credential_id: ID of the credential to set as default.

        Returns:
            API response dict.
        """
        logger.info("Setting default credential %s at %s", credential_id, endpoint_url)
        return self._client.post(endpoint_url, body={"id": credential_id})
