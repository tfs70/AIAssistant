"""Elasticsearch async client factory."""

import os
from typing import Any, Optional


def create_elasticsearch_client(
    url: Optional[str] = None,
    api_key: Optional[str] = None,
    username: Optional[str] = None,
    password: Optional[str] = None,
) -> Any:
    """Create an async Elasticsearch client from explicit or environment configuration."""
    try:
        from elasticsearch import AsyncElasticsearch
    except ImportError as exc:
        raise RuntimeError(
            "Elasticsearch adapter requires the 'elasticsearch' package."
        ) from exc

    client_url = url or os.getenv("PERSIS_AI_ELASTICSEARCH_URL")
    if not client_url:
        raise ValueError("PERSIS_AI_ELASTICSEARCH_URL is required.")

    resolved_api_key = api_key or os.getenv("PERSIS_AI_ELASTICSEARCH_API_KEY")
    resolved_username = username or os.getenv("PERSIS_AI_ELASTICSEARCH_USERNAME")
    resolved_password = password or os.getenv("PERSIS_AI_ELASTICSEARCH_PASSWORD")

    options = {"request_timeout": 30, "max_retries": 2, "retry_on_timeout": True}

    # Development environments may use Elasticsearch's self-signed HTTP certificate.
    # Keep certificate verification enabled by default; disable it only when explicitly
    # requested through PERSIS_AI_ELASTICSEARCH_VERIFY_CERTS=false.
    verify_certs_value = os.getenv("PERSIS_AI_ELASTICSEARCH_VERIFY_CERTS", "true").strip().lower()
    if verify_certs_value not in {"true", "false", "1", "0", "yes", "no"}:
        raise ValueError(
            "PERSIS_AI_ELASTICSEARCH_VERIFY_CERTS must be a boolean value."
        )
    verify_certs = verify_certs_value in {"true", "1", "yes"}
    if client_url.lower().startswith("https://"):
        options["verify_certs"] = verify_certs
        options["ssl_show_warn"] = verify_certs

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
