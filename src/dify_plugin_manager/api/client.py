"""Base HTTP client for the Dify Console API.

Provides authenticated HTTP methods (GET, POST, PUT, DELETE) against
a Dify instance.  All other API modules inherit from this base.
"""

from __future__ import annotations

import logging
from typing import Any

import requests

logger = logging.getLogger(__name__)


class DifyClient:
    """Low-level HTTP client for the Dify Console API.

    Args:
        base_url: Root URL of the Dify console API (e.g. ``http://localhost/console/api``).
        api_key: Dify console API token for authentication.
        timeout: Default request timeout in seconds.
    """

    def __init__(self, base_url: str, api_key: str, timeout: int = 30) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        })

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        """Send a GET request.

        Args:
            path: API endpoint path (e.g. ``/workspaces/current/plugin/list``).
            params: Optional query parameters.

        Returns:
            Parsed JSON response body.

        Raises:
            requests.HTTPError: If the response status code indicates failure.
        """
        url = f"{self.base_url}{path}"
        logger.debug("GET %s params=%s", url, params)
        response = self._session.get(url, params=params, timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def post(self, path: str, body: dict[str, Any] | None = None) -> Any:
        """Send a POST request.

        Args:
            path: API endpoint path.
            body: JSON request body.

        Returns:
            Parsed JSON response body.

        Raises:
            requests.HTTPError: If the response status code indicates failure.
        """
        url = f"{self.base_url}{path}"
        logger.debug("POST %s body=%s", url, body)
        response = self._session.post(url, json=body or {}, timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def put(self, path: str, body: dict[str, Any] | None = None) -> Any:
        """Send a PUT request."""
        url = f"{self.base_url}{path}"
        logger.debug("PUT %s body=%s", url, body)
        response = self._session.put(url, json=body or {}, timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def delete(self, path: str, body: dict[str, Any] | None = None) -> Any:
        """Send a DELETE request."""
        url = f"{self.base_url}{path}"
        logger.debug("DELETE %s body=%s", url, body)
        response = self._session.delete(url, json=body or {}, timeout=self.timeout)
        response.raise_for_status()
        return response.json()

    def upload(self, path: str, file_path: str, field_name: str = "pkg") -> Any:
        """Upload a file via multipart form POST.

        Args:
            path: API endpoint path.
            file_path: Path to the file to upload.
            field_name: Form field name (``pkg`` for plugins, ``bundle`` for bundles).

        Returns:
            Parsed JSON response body.
        """
        url = f"{self.base_url}{path}"
        logger.debug("UPLOAD %s file=%s field=%s", url, file_path, field_name)
        with open(file_path, "rb") as f:
            files = {field_name: f}
            headers = {"Authorization": f"Bearer {self.api_key}"}
            response = requests.post(url, files=files, headers=headers, timeout=self.timeout)
        response.raise_for_status()
        return response.json()
