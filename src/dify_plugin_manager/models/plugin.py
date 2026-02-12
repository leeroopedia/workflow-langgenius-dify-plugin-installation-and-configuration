"""Domain models for Dify plugins, tools, and credentials.

These models mirror the TypeScript types used in the Dify frontend
(web/app/components/plugins/types.ts, web/app/components/tools/types.ts)
and provide a typed Python interface for the plugin management API.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class TaskStatus(str, Enum):
    """Status of an async plugin installation task."""
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"


class InstallationSource(str, Enum):
    """Source from which a plugin can be installed."""
    MARKETPLACE = "marketplace"
    GITHUB = "github"
    LOCAL = "local"


class PluginCategory(str, Enum):
    """Plugin category classification."""
    TOOL = "tool"
    MODEL = "model"
    EXTENSION = "extension"
    AGENT_STRATEGY = "agent_strategy"
    BUNDLE = "bundle"


@dataclass
class Plugin:
    """Represents a plugin available in the marketplace."""

    plugin_id: str
    name: str
    org: str = ""
    author: str = ""
    description: str = ""
    icon: str = ""
    category: str = ""
    version: str = ""
    latest_version: str = ""
    install_count: int = 0
    tags: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Plugin:
        return cls(
            plugin_id=data.get("plugin_id", data.get("id", "")),
            name=data.get("name", ""),
            org=data.get("org", ""),
            author=data.get("author", ""),
            description=data.get("description", ""),
            icon=data.get("icon", ""),
            category=data.get("category", ""),
            version=data.get("version", ""),
            latest_version=data.get("latest_version", ""),
            install_count=data.get("install_count", 0),
            tags=data.get("tags", []),
        )

    @property
    def unique_identifier(self) -> str:
        """Construct the marketplace unique identifier."""
        org = self.org or self.author
        if org and self.name and self.version:
            return f"{org}/{self.name}:{self.version}"
        return self.plugin_id

    def __repr__(self) -> str:
        return f"Plugin(name={self.name!r}, org={self.org!r}, version={self.version!r})"


@dataclass
class PluginDetail:
    """Detailed information about an installed plugin."""

    id: str
    plugin_id: str
    name: str
    version: str
    enabled: bool = True
    installation_id: str = ""
    source: str = ""
    meta: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PluginDetail:
        return cls(
            id=data.get("id", ""),
            plugin_id=data.get("plugin_id", ""),
            name=data.get("name", ""),
            version=data.get("version", ""),
            enabled=data.get("enabled", True),
            installation_id=data.get("installation_id", data.get("id", "")),
            source=data.get("source", ""),
            meta=data.get("meta", {}),
        )

    def __repr__(self) -> str:
        return f"PluginDetail(name={self.name!r}, version={self.version!r}, enabled={self.enabled})"


@dataclass
class PluginSearchParams:
    """Parameters for searching plugins in the marketplace."""

    query: str = ""
    category: str = ""
    sort_by: str = "popular"
    sort_order: str = "desc"
    tags: list[str] = field(default_factory=list)
    page: int = 1
    page_size: int = 40
    plugin_type: str = "plugins"  # "plugins" or "bundles"

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "page": self.page,
            "page_size": self.page_size,
            "sort_by": self.sort_by,
            "sort_order": self.sort_order,
        }
        if self.query:
            result["query"] = self.query
        if self.category and self.category != "all":
            result["category"] = self.category
        if self.tags:
            result["tags"] = self.tags
        return result


@dataclass
class InstallPackageResponse:
    """Response from a plugin installation request."""

    task_id: str = ""
    all_installed: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> InstallPackageResponse:
        return cls(
            task_id=data.get("task_id", ""),
            all_installed=data.get("all_installed", False),
        )


@dataclass
class PluginTask:
    """An async plugin installation/upgrade task."""

    id: str
    plugin_id: str
    status: TaskStatus
    message: str = ""
    created_at: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PluginTask:
        return cls(
            id=data.get("id", ""),
            plugin_id=data.get("plugin_id", data.get("plugin_unique_identifier", "")),
            status=TaskStatus(data.get("status", "running")),
            message=data.get("message", ""),
            created_at=data.get("created_at", ""),
        )

    def __repr__(self) -> str:
        return f"PluginTask(id={self.id!r}, status={self.status.value})"


@dataclass
class Credential:
    """A stored credential for a plugin."""

    id: str
    name: str
    credential_type: str = ""
    is_default: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Credential:
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            credential_type=data.get("credential_type", data.get("type", "")),
            is_default=data.get("is_default", False),
        )


@dataclass
class Permission:
    """Workspace-level plugin permission settings."""

    install_from_marketplace: bool = True
    install_from_github: bool = True
    install_from_local: bool = True
    debug_mode: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "install_from_marketplace": self.install_from_marketplace,
            "install_from_github": self.install_from_github,
            "install_from_local": self.install_from_local,
            "debug_mode": self.debug_mode,
        }


@dataclass
class ToolCollection:
    """A collection of tools provided by a plugin or built-in provider."""

    id: str
    name: str
    type: str = ""
    description: str = ""
    icon: str = ""
    is_team_authorization: bool = False
    tools: list[dict[str, Any]] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ToolCollection:
        return cls(
            id=data.get("id", ""),
            name=data.get("name", ""),
            type=data.get("type", ""),
            description=data.get("description", ""),
            icon=data.get("icon", ""),
            is_team_authorization=data.get("is_team_authorization", False),
            tools=data.get("tools", []),
        )

    def __repr__(self) -> str:
        return f"ToolCollection(name={self.name!r}, type={self.type!r})"


@dataclass
class ToolWithProvider:
    """A tool along with its provider information."""

    name: str
    provider_name: str
    provider_type: str = ""
    description: str = ""
    parameters: list[dict[str, Any]] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ToolWithProvider:
        return cls(
            name=data.get("name", ""),
            provider_name=data.get("provider_name", data.get("provider", {}).get("name", "")),
            provider_type=data.get("provider_type", data.get("provider", {}).get("type", "")),
            description=data.get("description", ""),
            parameters=data.get("parameters", []),
        )

    def __repr__(self) -> str:
        return f"ToolWithProvider(name={self.name!r}, provider={self.provider_name!r})"
