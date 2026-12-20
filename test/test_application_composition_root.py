import asyncio

import pytest

import application.composition_root as composition_root


class FakePool:
    def __init__(self):
        self.close_calls = 0
        self.wait_closed_calls = 0

    def close(self):
        self.close_calls += 1

    async def wait_closed(self):
        self.wait_closed_calls += 1


class FakeElasticsearchClient:
    def __init__(self):
        self.close_calls = 0

    async def close(self):
        self.close_calls += 1


def test_composition_root_builds_repositories_over_shared_resources(monkeypatch):
    monkeypatch.setattr(composition_root, "load_dotenv", lambda: None)
    pool = FakePool()
    client = FakeElasticsearchClient()
    monkeypatch.setenv("PERSIS_AI_SQLSERVER_DSN", "test-dsn")
    monkeypatch.setenv("PERSIS_AI_ELASTICSEARCH_URL", "http://localhost:9200")
    monkeypatch.setattr(composition_root, "create_sql_server_pool", lambda dsn: _pool(pool, dsn))
    monkeypatch.setattr(
        composition_root,
        "create_elasticsearch_client",
        lambda url: _client(client, url),
    )

    resources = asyncio.run(composition_root.create_application_resources())

    assert resources.sql_pool is pool
    assert resources.elasticsearch_client is client
    assert resources.approval_repository._pool is pool
    assert resources.clarification_repository._pool is pool
    assert resources.conversation_state_repository._pool is pool
    assert resources.idempotency_ledger_repository._pool is pool
    assert resources.task_state_repository._pool is pool
    assert resources.history_repository._client is client

    asyncio.run(resources.close())
    asyncio.run(resources.close())

    assert pool.close_calls == 1
    assert pool.wait_closed_calls == 1
    assert client.close_calls == 1


def test_composition_root_closes_sql_pool_if_elasticsearch_creation_fails(monkeypatch):
    monkeypatch.setattr(composition_root, "load_dotenv", lambda: None)
    pool = FakePool()
    monkeypatch.setenv("PERSIS_AI_SQLSERVER_DSN", "test-dsn")
    monkeypatch.setenv("PERSIS_AI_ELASTICSEARCH_URL", "http://localhost:9200")
    monkeypatch.setattr(composition_root, "create_sql_server_pool", lambda dsn: _pool(pool, dsn))

    def fail_client(url):
        raise RuntimeError("Elasticsearch initialization failed")

    monkeypatch.setattr(composition_root, "create_elasticsearch_client", fail_client)

    with pytest.raises(RuntimeError, match="Elasticsearch initialization failed"):
        asyncio.run(composition_root.create_application_resources())

    assert pool.close_calls == 1
    assert pool.wait_closed_calls == 1


def test_composition_root_requires_both_storage_settings(monkeypatch):
    monkeypatch.setattr(composition_root, "load_dotenv", lambda: None)
    monkeypatch.delenv("PERSIS_AI_SQLSERVER_DSN", raising=False)
    monkeypatch.delenv("PERSIS_AI_ELASTICSEARCH_URL", raising=False)

    with pytest.raises(ValueError, match="PERSIS_AI_SQLSERVER_DSN"):
        asyncio.run(composition_root.create_application_resources())


async def _pool(pool, dsn):
    assert dsn == "test-dsn"
    return pool


def _client(client, url):
    assert url == "http://localhost:9200"
    return client
