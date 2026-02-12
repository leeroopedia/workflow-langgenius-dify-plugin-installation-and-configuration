"""Client for Dify plugin lifecycle API endpoints.

Covers install, upgrade, uninstall, task monitoring, permissions,
and preferences — mirroring web/service/plugins.ts.
"""

from __future__ import annotations

import logging
import time
from typing import Any

from ..models.plugin import (
    InstallPackageResponse,
    PluginDetail,
    PluginTask,
    TaskStatus,
)
from .client import DifyClient

logger = logging.getLogger(__name__)


class PluginClient:
    """High-level client for Dify plugin management operations.

    Args:
        client: An authenticated DifyClient instance.
    """

    def __init__(self, client: DifyClient) -> None:
        self._client = client

    # ── Listing ──────────────────────────────────────────────────────

    def list_installed(self, page: int = 1, page_size: int = 100) -> list[PluginDetail]:
        """List installed plugins in the current workspace.

        Args:
            page: Page number (1-indexed).
            page_size: Number of plugins per page.

        Returns:
            List of PluginDetail objects.
        """
        logger.info("Listing installed plugins page=%d", page)
        data = self._client.get(
            "/workspaces/current/plugin/list",
            params={"page": page, "page_size": page_size},
        )
        return [PluginDetail.from_dict(p) for p in data.get("plugins", [])]

    # ── Installation ─────────────────────────────────────────────────

    def install_from_marketplace(self, unique_identifier: str) -> InstallPackageResponse:
        """Install a plugin from the Dify Marketplace.

        Corresponds to ``POST /workspaces/current/plugin/install/marketplace``.

        Args:
            unique_identifier: Plugin unique identifier
                (e.g. ``langgenius/google_search:0.1.0``).

        Returns:
            Installation response with task_id for async tracking.
        """
        logger.info("Installing from marketplace: %s", unique_identifier)
        data = self._client.post(
            "/workspaces/current/plugin/install/marketplace",
            body={"plugin_unique_identifiers": [unique_identifier]},
        )
        return InstallPackageResponse.from_dict(data)

    def install_from_github(
        self,
        repo: str,
        version: str,
        package: str,
        unique_identifier: str,
    ) -> InstallPackageResponse:
        """Install a plugin from a GitHub repository release.

        Corresponds to ``POST /workspaces/current/plugin/install/github``.

        Args:
            repo: GitHub repository URL (e.g. ``https://github.com/org/repo``).
            version: Release version tag.
            package: Package filename from the release.
            unique_identifier: Plugin unique identifier.

        Returns:
            Installation response with task_id.
        """
        logger.info("Installing from GitHub: %s@%s", repo, version)
        data = self._client.post(
            "/workspaces/current/plugin/install/github",
            body={
                "repo": repo,
                "version": version,
                "package": package,
                "plugin_unique_identifier": unique_identifier,
            },
        )
        return InstallPackageResponse.from_dict(data)

    def install_from_local(self, file_path: str, is_bundle: bool = False) -> InstallPackageResponse:
        """Install a plugin from a local .difypkg file.

        Args:
            file_path: Path to the plugin package file.
            is_bundle: Whether the file is a bundle package.

        Returns:
            Installation response with task_id.
        """
        field = "bundle" if is_bundle else "pkg"
        endpoint = f"/workspaces/current/plugin/upload/{field}"
        logger.info("Uploading local plugin: %s", file_path)
        upload_data = self._client.upload(endpoint, file_path, field_name=field)
        unique_id = upload_data.get("unique_identifier", "")

        install_endpoint = "/workspaces/current/plugin/install/pkg"
        data = self._client.post(
            install_endpoint,
            body={"plugin_unique_identifiers": [unique_id]},
        )
        return InstallPackageResponse.from_dict(data)

    # ── Upload from GitHub (pre-install) ──────────────────────────────

    def upload_from_github(self, repo: str, version: str, package: str) -> str:
        """Upload a plugin from GitHub to get its unique identifier.

        Corresponds to ``POST /workspaces/current/plugin/upload/github``.

        Args:
            repo: GitHub repository URL.
            version: Release version tag.
            package: Package filename.

        Returns:
            The plugin unique identifier string.
        """
        logger.info("Uploading from GitHub: %s@%s pkg=%s", repo, version, package)
        data = self._client.post(
            "/workspaces/current/plugin/upload/github",
            body={"repo": repo, "version": version, "package": package},
        )
        return data.get("unique_identifier", "")

    # ── Upgrade ──────────────────────────────────────────────────────

    def upgrade_from_marketplace(
        self,
        original_identifier: str,
        new_identifier: str,
    ) -> InstallPackageResponse:
        """Upgrade an installed plugin from the marketplace.

        Corresponds to ``POST /workspaces/current/plugin/upgrade/marketplace``.

        Args:
            original_identifier: Currently installed plugin unique identifier.
            new_identifier: New version unique identifier.

        Returns:
            Installation response with task_id.
        """
        logger.info("Upgrading %s -> %s", original_identifier, new_identifier)
        data = self._client.post(
            "/workspaces/current/plugin/upgrade/marketplace",
            body={
                "original_plugin_unique_identifier": original_identifier,
                "new_plugin_unique_identifier": new_identifier,
            },
        )
        return InstallPackageResponse.from_dict(data)

    # ── Uninstall ────────────────────────────────────────────────────

    def uninstall(self, plugin_installation_id: str) -> dict[str, Any]:
        """Uninstall a plugin by its installation ID.

        Corresponds to ``POST /workspaces/current/plugin/uninstall``.

        Args:
            plugin_installation_id: The installation ID of the plugin.

        Returns:
            API response dict.
        """
        logger.info("Uninstalling plugin: %s", plugin_installation_id)
        return self._client.post(
            "/workspaces/current/plugin/uninstall",
            body={"plugin_installation_id": plugin_installation_id},
        )

    # ── Task Monitoring ──────────────────────────────────────────────

    def list_tasks(self, page: int = 1, page_size: int = 100) -> list[PluginTask]:
        """List plugin installation/upgrade tasks.

        Args:
            page: Page number.
            page_size: Tasks per page.

        Returns:
            List of PluginTask objects.
        """
        data = self._client.get(
            f"/workspaces/current/plugin/tasks?page={page}&page_size={page_size}"
        )
        return [PluginTask.from_dict(t) for t in data.get("tasks", [])]

    def check_task_status(self, task_id: str) -> PluginTask:
        """Check the status of a specific task.

        Args:
            task_id: Task identifier.

        Returns:
            PluginTask with current status.
        """
        data = self._client.get(f"/workspaces/current/plugin/tasks/{task_id}")
        return PluginTask.from_dict(data)

    def wait_for_task(
        self,
        task_id: str,
        poll_interval: float = 5.0,
        timeout: float = 120.0,
    ) -> PluginTask:
        """Poll a task until it completes or times out.

        Args:
            task_id: Task identifier.
            poll_interval: Seconds between polls.
            timeout: Maximum wait time in seconds.

        Returns:
            Final PluginTask state.

        Raises:
            TimeoutError: If the task does not complete within the timeout.
        """
        logger.info("Waiting for task %s (timeout=%ds)", task_id, timeout)
        start = time.monotonic()
        while True:
            task = self.check_task_status(task_id)
            if task.status in (TaskStatus.SUCCESS, TaskStatus.FAILED):
                logger.info("Task %s finished with status=%s", task_id, task.status.value)
                return task
            elapsed = time.monotonic() - start
            if elapsed >= timeout:
                raise TimeoutError(
                    f"Task {task_id} did not complete within {timeout}s "
                    f"(last status: {task.status.value})"
                )
            time.sleep(poll_interval)

    # ── Permissions ──────────────────────────────────────────────────

    def update_permissions(self, permissions: dict[str, Any]) -> dict[str, Any]:
        """Update workspace plugin permission settings.

        Corresponds to ``POST /workspaces/current/plugin/permission/change``.

        Args:
            permissions: Permission settings dict.

        Returns:
            API response dict.
        """
        logger.info("Updating plugin permissions")
        return self._client.post(
            "/workspaces/current/plugin/permission/change",
            body=permissions,
        )

    # ── Preferences ──────────────────────────────────────────────────

    def get_preferences(self) -> dict[str, Any]:
        """Fetch plugin preferences (reference settings).

        Corresponds to ``GET /workspaces/current/plugin/preferences/fetch``.

        Returns:
            Preferences dict.
        """
        return self._client.get("/workspaces/current/plugin/preferences/fetch")

    def update_preferences(self, preferences: dict[str, Any]) -> dict[str, Any]:
        """Update plugin preferences.

        Corresponds to ``POST /workspaces/current/plugin/preferences/change``.

        Args:
            preferences: Updated preference settings.

        Returns:
            API response dict.
        """
        logger.info("Updating plugin preferences")
        return self._client.post(
            "/workspaces/current/plugin/preferences/change",
            body=preferences,
        )
