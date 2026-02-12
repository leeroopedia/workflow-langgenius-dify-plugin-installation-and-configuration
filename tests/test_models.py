"""Tests for domain model deserialization."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dify_plugin_manager.models.plugin import (
    InstallPackageResponse,
    Plugin,
    PluginDetail,
    PluginSearchParams,
    PluginTask,
    TaskStatus,
    ToolCollection,
    ToolWithProvider,
)


def test_plugin_from_dict() -> None:
    data = {
        "plugin_id": "langgenius/google_search:0.1.0",
        "name": "google_search",
        "org": "langgenius",
        "description": "Google Search plugin",
        "version": "0.1.0",
        "category": "tool",
        "tags": ["search", "web"],
    }
    plugin = Plugin.from_dict(data)
    assert plugin.name == "google_search"
    assert plugin.org == "langgenius"
    assert plugin.version == "0.1.0"
    assert plugin.unique_identifier == "langgenius/google_search:0.1.0"
    assert "google_search" in repr(plugin)


def test_plugin_from_dict_fallback_id() -> None:
    data = {"id": "test-id", "name": "test"}
    plugin = Plugin.from_dict(data)
    assert plugin.plugin_id == "test-id"


def test_plugin_detail_from_dict() -> None:
    data = {
        "id": "inst-123",
        "plugin_id": "org/name:1.0",
        "name": "my-plugin",
        "version": "1.0",
        "enabled": False,
    }
    detail = PluginDetail.from_dict(data)
    assert detail.installation_id == "inst-123"
    assert detail.enabled is False
    assert "my-plugin" in repr(detail)


def test_search_params_to_dict() -> None:
    params = PluginSearchParams(query="test", category="tool", tags=["a"])
    result = params.to_dict()
    assert result["query"] == "test"
    assert result["category"] == "tool"
    assert result["tags"] == ["a"]
    assert result["page"] == 1


def test_search_params_empty_category() -> None:
    params = PluginSearchParams(category="all")
    result = params.to_dict()
    assert "category" not in result


def test_install_package_response() -> None:
    data = {"task_id": "t-1", "all_installed": True}
    resp = InstallPackageResponse.from_dict(data)
    assert resp.task_id == "t-1"
    assert resp.all_installed is True


def test_plugin_task_from_dict() -> None:
    data = {"id": "task-1", "plugin_id": "org/name", "status": "success"}
    task = PluginTask.from_dict(data)
    assert task.status == TaskStatus.SUCCESS
    assert "task-1" in repr(task)


def test_tool_collection_from_dict() -> None:
    data = {
        "id": "coll-1",
        "name": "Google",
        "type": "builtin",
        "is_team_authorization": True,
    }
    coll = ToolCollection.from_dict(data)
    assert coll.is_team_authorization is True
    assert "Google" in repr(coll)


def test_tool_with_provider_from_dict() -> None:
    data = {
        "name": "search",
        "provider_name": "google",
        "description": "Web search",
    }
    tool = ToolWithProvider.from_dict(data)
    assert tool.name == "search"
    assert tool.provider_name == "google"
    assert "search" in repr(tool)


if __name__ == "__main__":
    test_plugin_from_dict()
    test_plugin_from_dict_fallback_id()
    test_plugin_detail_from_dict()
    test_search_params_to_dict()
    test_search_params_empty_category()
    test_install_package_response()
    test_plugin_task_from_dict()
    test_tool_collection_from_dict()
    test_tool_with_provider_from_dict()
    print("All tests passed!")
