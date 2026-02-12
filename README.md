# Dify Plugin Installation and Configuration

> A Python CLI toolkit for discovering, installing, configuring, and managing plugins on the Dify AI platform.

## Overview

### What is this?

This project provides a set of command-line tools that automate the complete plugin lifecycle on [Dify](https://github.com/langgenius/dify) — an open-source LLM application development platform. Instead of clicking through the web UI, you can browse the marketplace, install plugins, set up API keys, and manage your plugin inventory from the terminal or within automation scripts.

### Why use this?

Managing plugins through the Dify web interface works well for occasional use, but becomes tedious when you need to:
- Set up multiple Dify workspaces with the same plugin configuration
- Automate plugin deployment as part of infrastructure-as-code pipelines
- Batch-install plugins across environments (dev, staging, production)
- Script credential rotation for plugin API keys

Without this toolkit, each of these tasks requires manual interaction with the web UI for every plugin and every workspace.

### When to use this?

Use this toolkit when you need programmatic control over Dify plugins:

**Example use cases:**
- Automating Dify workspace provisioning with pre-configured plugins
- CI/CD pipelines that deploy plugin updates across environments
- Scripting bulk installation of plugins from a manifest file
- Building custom admin dashboards that manage Dify plugin state

---

## Quick Start

### Prerequisites

- Python 3.10+
- A running Dify instance (self-hosted or cloud)
- A Dify Console API key

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-langgenius-dify-plugin-installation-and-configuration.git
cd workflow-langgenius-dify-plugin-installation-and-configuration
pip install -r requirements.txt
```

### Basic Usage

```bash
# Set your Dify credentials
export DIFY_BASE_URL="http://localhost/console/api"
export DIFY_API_KEY="your-api-key-here"

# Browse the marketplace
python scripts/browse_plugins.py --query "google search"

# Install a plugin
python scripts/install_plugin.py marketplace langgenius/google_search:0.1.0

# Configure credentials
python scripts/configure_credentials.py add \
    --provider google_search \
    --type api_key \
    --credentials '{"api_key": "your-google-api-key"}'

# List installed plugins and tools
python scripts/manage_plugins.py list
python scripts/manage_plugins.py tools
```

---

## Project Structure

```
workflow-langgenius-dify-plugin-installation-and-configuration/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml              # Default configuration (URLs, timeouts, search defaults)
├── src/
│   └── dify_plugin_manager/
│       ├── __init__.py
│       ├── api/                   # REST API client modules
│       │   ├── __init__.py
│       │   ├── client.py          # Base HTTP client with auth
│       │   ├── marketplace.py     # Marketplace browsing and search
│       │   ├── plugins.py         # Plugin install/upgrade/uninstall/tasks
│       │   └── tools.py           # Tool provider management
│       ├── auth/                  # Credential and OAuth management
│       │   ├── __init__.py
│       │   └── credentials.py     # Add/update/delete credentials, OAuth URL
│       ├── models/                # Domain models
│       │   ├── __init__.py
│       │   └── plugin.py          # Plugin, PluginDetail, ToolCollection, etc.
│       └── utils/                 # Configuration and helpers
│           ├── __init__.py
│           └── config.py          # YAML config loader with env var overrides
├── scripts/                       # CLI entry points (one per workflow step)
│   ├── browse_plugins.py          # Step 1: Discover plugins
│   ├── install_plugin.py          # Step 2: Install from marketplace/GitHub/local
│   ├── configure_credentials.py   # Steps 3-4: Set up credentials and settings
│   └── manage_plugins.py          # Steps 5-6: List, upgrade, uninstall, view tools
└── tests/
    ├── __init__.py
    ├── test_models.py             # Model deserialization tests
    └── test_config.py             # Configuration loading tests
```

**Why this structure?**

This project wraps a REST API for platform automation, so it follows a client-library pattern: the `api/` directory mirrors the Dify backend endpoints (marketplace, plugins, tools), `auth/` isolates credential logic, and `models/` provides typed Python dataclasses that mirror the TypeScript types in the Dify frontend. Each script in `scripts/` corresponds to one or more steps in the plugin lifecycle workflow.

---

## Configuration

Configuration is loaded from `config/default.yaml` with environment variable overrides.

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `dify.base_url` | Dify Console API base URL | `http://localhost/console/api` |
| `dify.marketplace_url` | Dify Marketplace API URL | `https://marketplace.dify.ai/api/v1` |
| `install.timeout` | Max seconds to wait for installation | `120` |
| `install.poll_interval` | Seconds between task status polls | `5` |
| `search.page_size` | Default results per page | `40` |
| `search.sort_by` | Default sort field | `popular` |

### Environment Variables

| Variable | Overrides |
|----------|-----------|
| `DIFY_BASE_URL` | `dify.base_url` |
| `DIFY_API_KEY` | API authentication (required for all operations except browsing) |
| `DIFY_MARKETPLACE_URL` | `dify.marketplace_url` |

---

## Detailed Usage

### Step-by-Step Guide

The workflow follows six steps that mirror the Dify plugin lifecycle:

#### Step 1: Browse and Discover Plugins

```bash
# Search by keyword
python scripts/browse_plugins.py --query "dall-e"

# Filter by category
python scripts/browse_plugins.py --category model

# List marketplace collections
python scripts/browse_plugins.py --collections

# Sort by newest
python scripts/browse_plugins.py --sort newest --page-size 10
```

#### Step 2: Install a Plugin

```bash
# From the Dify Marketplace (most common)
python scripts/install_plugin.py marketplace langgenius/google_search:0.1.0

# From a GitHub repository release
python scripts/install_plugin.py github \
    --repo https://github.com/langgenius/dify-plugin-google-search \
    --version 0.1.0 \
    --package google_search.difypkg

# From a local .difypkg file
python scripts/install_plugin.py local ./my-custom-plugin.difypkg

# Don't wait for async installation to finish
python scripts/install_plugin.py marketplace langgenius/openai:0.5.0 --no-wait
```

#### Step 3: Configure Credentials

```bash
# View what credentials a provider needs
python scripts/configure_credentials.py schema --provider google_search

# Add an API key credential
python scripts/configure_credentials.py add \
    --provider google_search \
    --type api_key \
    --credentials '{"api_key": "AIza...", "cx": "your-cx-id"}'

# Get an OAuth URL for browser-based authorization
python scripts/configure_credentials.py oauth --provider notion

# Update an existing credential
python scripts/configure_credentials.py update \
    --provider openai \
    --credential-id cred-abc123 \
    --credentials '{"api_key": "sk-new-key"}'

# Delete a credential
python scripts/configure_credentials.py delete \
    --provider old_service \
    --credential-id cred-xyz789
```

#### Steps 4-5: Manage and Integrate

```bash
# List installed plugins
python scripts/manage_plugins.py list

# View all available tool providers (built-in + plugin-provided)
python scripts/manage_plugins.py tools

# View plugin preferences
python scripts/manage_plugins.py preferences

# Upgrade a plugin to a newer version
python scripts/manage_plugins.py upgrade \
    --current langgenius/google_search:0.1.0 \
    --new langgenius/google_search:0.2.0

# Uninstall a plugin
python scripts/manage_plugins.py uninstall --id <installation-id>

# Check running installation tasks
python scripts/manage_plugins.py tasks
```

### Advanced Options

All scripts support:
- `--config path/to/config.yaml` — Use a custom configuration file
- `--base-url http://...` — Override the Dify API URL
- `--api-key <key>` — Override the API key (alternative to `DIFY_API_KEY` env var)
- `--help` — Show full usage information

---

## Development

### Running Tests

```bash
# Run all tests
python tests/test_models.py
python tests/test_config.py

# Or with pytest if installed
pip install pytest
pytest tests/
```

### Code Style

The project uses type hints throughout and follows Python typing best practices. All public functions include docstrings with Args/Returns documentation.

---

## References

- [Dify GitHub Repository](https://github.com/langgenius/dify) — Source platform
- [Dify Documentation](https://docs.dify.ai) — Official platform docs
- [Dify Marketplace](https://marketplace.dify.ai) — Browse available plugins
- Source API implementations: `web/service/plugins.ts`, `web/service/use-plugins.ts`, `web/service/tools.ts`, `web/contract/marketplace.ts`

---

## License

MIT
