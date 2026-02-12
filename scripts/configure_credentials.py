#!/usr/bin/env python3
"""Configure credentials for an installed Dify plugin.

Usage:
    # Add API key credential for a tool provider
    python scripts/configure_credentials.py add \\
        --provider google_search \\
        --type api_key \\
        --credentials '{"api_key": "your-key-here"}'

    # List credential schema for a provider
    python scripts/configure_credentials.py schema --provider google_search

    # Get OAuth URL for a plugin
    python scripts/configure_credentials.py oauth --provider notion
"""

import argparse
import json
import logging
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from dify_plugin_manager.api.client import DifyClient
from dify_plugin_manager.auth.credentials import CredentialManager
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
    parser.add_argument("--config", type=str, default=None, help="Config file path")
    parser.add_argument("--base-url", type=str, default=None, help="Dify API base URL")
    parser.add_argument("--api-key", type=str, default=None, help="Dify API key")

    subparsers = parser.add_subparsers(dest="action", required=True)

    # Add credential
    add_parser = subparsers.add_parser("add", help="Add a credential")
    add_parser.add_argument("--provider", required=True, help="Plugin provider name")
    add_parser.add_argument("--type", required=True, dest="cred_type", help="Credential type")
    add_parser.add_argument(
        "--credentials", required=True,
        help='JSON string of credentials (e.g. \'{"api_key": "sk-..."}\')',
    )
    add_parser.add_argument("--name", default="", help="Display name for the credential")

    # Schema
    schema_parser = subparsers.add_parser("schema", help="View credential schema")
    schema_parser.add_argument("--provider", required=True, help="Plugin provider name")

    # OAuth
    oauth_parser = subparsers.add_parser("oauth", help="Get OAuth authorization URL")
    oauth_parser.add_argument("--provider", required=True, help="Plugin provider name")

    # Update
    update_parser = subparsers.add_parser("update", help="Update an existing credential")
    update_parser.add_argument("--provider", required=True, help="Plugin provider name")
    update_parser.add_argument("--credential-id", required=True, help="Credential ID to update")
    update_parser.add_argument("--credentials", default=None, help="New credentials JSON")
    update_parser.add_argument("--name", default=None, help="New display name")

    # Delete
    delete_parser = subparsers.add_parser("delete", help="Delete a credential")
    delete_parser.add_argument("--provider", required=True, help="Plugin provider name")
    delete_parser.add_argument("--credential-id", required=True, help="Credential ID to delete")

    args = parser.parse_args()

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
    cred_manager = CredentialManager(client)

    # Build endpoint URL from provider name
    base_auth_url = f"/auth/plugin/tool/{args.provider}"

    if args.action == "schema":
        schema_url = f"/workspaces/current/tool-provider/builtin/{args.provider}/credentials_schema"
        schema = cred_manager.get_credential_schema(schema_url)
        print(f"\nCredential Schema for '{args.provider}':")
        print("-" * 40)
        for field in schema:
            name = field.get("name", field.get("variable", "unknown"))
            field_type = field.get("type", "string")
            required = field.get("required", False)
            label = field.get("label", {}).get("en_US", name) if isinstance(field.get("label"), dict) else name
            print(f"  {label} ({name}): type={field_type}, required={required}")
        print()

    elif args.action == "add":
        credentials = json.loads(args.credentials)
        result = cred_manager.add_credential(
            endpoint_url=base_auth_url,
            credentials=credentials,
            credential_type=args.cred_type,
            name=args.name,
        )
        logger.info("Credential added successfully: %s", result)

    elif args.action == "oauth":
        oauth_url_endpoint = f"{base_auth_url}/oauth/url"
        result = cred_manager.get_oauth_url(oauth_url_endpoint)
        auth_url = result.get("authorization_url", "")
        print(f"\nOAuth Authorization URL:")
        print(f"  {auth_url}")
        print(f"\nOpen this URL in your browser to authorize the plugin.")
        print(f"State: {result.get('state', 'N/A')}")
        print()

    elif args.action == "update":
        credentials = json.loads(args.credentials) if args.credentials else None
        result = cred_manager.update_credential(
            endpoint_url=base_auth_url,
            credential_id=args.credential_id,
            credentials=credentials,
            name=args.name,
        )
        logger.info("Credential updated: %s", result)

    elif args.action == "delete":
        result = cred_manager.delete_credential(
            endpoint_url=base_auth_url,
            credential_id=args.credential_id,
        )
        logger.info("Credential deleted: %s", result)


if __name__ == "__main__":
    main()
