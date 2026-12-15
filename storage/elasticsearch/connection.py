"""Elasticsearch async client factory."""

import os
from typing import Any, Optional

from dotenv import load_dotenv

# Load project-local development settings without overriding real environment variables.
load_dotenv()


def create_elasticsearch_client(
    url: Optional[str] = None,
    api_key: Optional[str] = None,
    username: Optional[str] = None,
    password: Optional[str] = None,
    verify_certs: Optional[bool] = None,
    use_environment: bool = True,
) -> Any:
    """Create an async Elasticsearch client from explicit or environment configuration."""
    try:
        from elasticsearch import AsyncElasticsearch
    except ImportError as exc:
        raise RuntimeError(
            "Elasticsearch adapter requires the 'elasticsearch' package."
        ) from exc

    client_url = url or (
        os.getenv("PERSIS_AI_ELASTICSEARCH_URL") if use_environment else None
    )
    if not client_url:
        raise ValueError("PERSIS_AI_ELASTICSEARCH_URL is required.")

    resolved_api_key = api_key or (
        os.getenv("PERSIS_AI_ELASTICSEARCH_API_KEY") if use_environment else None
    )
    resolved_username = username or (
        os.getenv("PERSIS_AI_ELASTICSEARCH_USERNAME") if use_environment else None
    )
    resolved_password = password or (
        os.getenv("PERSIS_AI_ELASTICSEARCH_PASSWORD") if use_environment else None
    )

    options = {"request_timeout": 30, "max_retries": 2, "retry_on_timeout": True}

    # Keep TLS verification enabled by default for HTTPS connections.
    if verify_certs is None:
        verify_certs_value = (
            os.getenv("PERSIS_AI_ELASTICSEARCH_VERIFY_CERTS", "true")
            if use_environment else "true"
        ).strip().lower()
        if verify_certs_value not in {"true", "false", "1", "0", "yes", "no"}:
            raise ValueError(
                "PERSIS_AI_ELASTICSEARCH_VERIFY_CERTS must be a boolean value."
            )
        resolved_verify_certs = verify_certs_value in {"true", "1", "yes"}
    else:
        resolved_verify_certs = verify_certs

    if client_url.lower().startswith("https://"):
        options["verify_certs"] = resolved_verify_certs
        options["ssl_show_warn"] = resolved_verify_certs

    if resolved_api_key:
        options["api_key"] = resolved_api_key
    elif resolved_username or resolved_password:
        if not resolved_username or not resolved_password:
            raise ValueError(
                "Both PERSIS_AI_ELASTICSEARCH_USERNAME and "
                "PERSIS_AI_ELASTICSEARCH_PASSWORD are required for basic authentication."
            )
        options["basic_auth"] = (resolved_username, resolved_password)

    return AsyncElasticsearch(client_url, **options)
