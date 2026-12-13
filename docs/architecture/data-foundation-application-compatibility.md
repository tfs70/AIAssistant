# Data Foundation & Application Compatibility Matrix

Version: 0.1.0  
Status: Active implementation baseline  
Branch: `architecture/phase-0`

## Purpose

This document tracks compatibility between the existing Data Foundation/Application implementation and the revised architecture. It is an implementation control document, not a replacement for the detailed contracts.

The first implementation slice (Data Contracts) is recorded here. No claim is made that later slices are complete until their code, tests, and runtime verification are available.

## Compatibility matrix

| Area | Current implementation | Target contract | Status | Decision / next action |
|---|---|---|---|---|
| AccessContext | Immutable company_id + user_id | Trusted ownership context passed to repositories | Compatible | Keep unchanged |
| RequestContext | Not implemented | Application context containing AccessContext, correlation_id and configured domain_id | Implemented in Application Contracts | Propagate through Application Services in a later slice |
| History message model | MessageRecord with stable message_id and sequence_no | Append-only message identity, separate operation idempotency key | Compatible after clarification | Keep model; enforce behavior in Elasticsearch adapter |
| History ordered retrieval | get_messages with sequence cursor | Ordered conversation reconstruction | Compatible | Keep |
| History semantic retrieval | No repository method | Lexical/Semantic/Hybrid ranked search with owner filters | Contract added | Implement in Elasticsearch History adapter |
| Message idempotency | append_message accepted a key but return/duplicate semantics were unspecified | Same key + same immutable payload returns existing record; mismatch conflicts | Contract clarified | Implement and test in Elasticsearch adapter |
| Memory idempotency | upsert accepted a key but return/duplicate semantics were unspecified | Deterministic replay and conflict behavior | Contract clarified | Implement and test in Elasticsearch Memory adapter |
| SQL Conversation State | SQL Server adapter + CAS | Owner-scoped reads/writes and optimistic concurrency | Adapter present; expanded unit/live tests authored | Run focused unit suite and opt-in live SQL Server suite |
| SQL Task State | SQL Server adapter + CAS | Owner-scoped persistence and optimistic concurrency | Adapter present; expanded unit/live tests authored | Run focused unit suite and opt-in live SQL Server suite |
| SQL Clarification | SQL Server adapter + CAS and pending uniqueness | One pending clarification per conversation | Adapter present; expanded unit/live tests authored | Run focused unit suite and opt-in live SQL Server suite |
| SQL Approval | SQL Server adapter + PlanHash | Approval bound to exact plan snapshot | Adapter present; expanded unit/live tests authored | Run focused unit suite and opt-in live SQL Server suite |
| Elasticsearch History | No production adapter yet | Independent repository/index/mapping/lifecycle | Not implemented | Stage 2 implementation |
| Elasticsearch User Memory | No production adapter yet | Independent repository/index/mapping/lifecycle | Not implemented | Stage 2 implementation |
| Company Knowledge / RAG | Existing Chroma implementation | Elasticsearch-backed RAG with independent ACL and lifecycle | Legacy implementation | Stage 3 migration; do not mix with History/Memory adapters |
| Composition Root | No unified composition root | Owns configuration, provider construction and resource lifecycle | Not implemented | Build after storage adapters are available |
| Application Services | Legacy conversation module directly coordinates storage, memory, RAG and MCP | Application services depend on ports/contracts, not concrete adapters | Legacy implementation | Refactor incrementally after Data Foundation |
| UI / API | Streamlit calls legacy modules; API placeholders | UI calls application/API boundary; identity is server-trusted | Legacy implementation | Stage 7; keep local UI usable during migration |
| Authentication / Authorization | Development identity/testing path | Trusted identity and policy enforcement at server boundary | Not production-ready | Must be completed before production deployment |

## Data Contract slice — completed changes

### New application context

`RequestContext` is now defined with:
- `access_context: AccessContext`
- `correlation_id: str`
- `domain_id: str`

Repository contracts continue to accept only `AccessContext`. This intentionally prevents persistence adapters from depending on Application concerns.

### History search contract

Added:
- `HistorySearchMode`: lexical, semantic, hybrid
- `MessageSearchResult`: MessageRecord, score and optional matched_text
- `ConversationHistoryRepository.search_messages(...)`

Ownership filters must be applied by the persistence query before ranking.

### Idempotency contract

`append_message` and `upsert_user_memory` now return the persisted record. Identical retries return the existing record; reuse of a key with a different message/memory identity or payload raises `RepositoryConflictError`.

The idempotency key is distinct from `message_id`. It is scoped by owner and logical resource.

## Acceptance criteria for the Data Contract slice

- [x] RequestContext is owned by the Application package and separate from AccessContext.
- [x] Repository interfaces remain storage-agnostic.
- [x] History search supports lexical, semantic and hybrid modes.
- [x] History search returns ranked hits with message payload.
- [x] Idempotency behavior is explicit for message append and memory upsert.
- [x] Public exports include the new contracts.
- [x] Unit tests cover the new contract models.
- [ ] Run the focused contract tests locally.
- [ ] Review and align any existing consumers before implementing adapters.

## SQL Server adapter test slice — authored, awaiting execution

The SQL Server contract test file now covers all four repositories:
- owner mismatch is rejected before SQL execution;
- Conversation State and Task State updates include owner and expected-version predicates;
- Clarification and Approval resolution use pending-state compare-and-swap;
- Approval resolution remains bound to PlanHash;
- stale/concurrent updates produce RepositoryConflictError.

An opt-in live integration test was added at `test/integration/test_sql_server_data_foundation.py`. It exercises CRUD, cross-user read isolation, and two competing writers against a real SQL Server database. It is skipped unless `PERSIS_AI_SQLSERVER_DSN` is set.

Focused unit command:

```powershell
pytest -q test/test_data_contracts.py test/test_sql_server_repository_contracts.py test/test_sql_server_serialization.py
```

Before the live test, apply `sql/001_data_foundation.sql` to a dedicated test database, set `PERSIS_AI_SQLSERVER_DSN` to its ODBC connection string, then run:

```powershell
pytest -q test/integration/test_sql_server_data_foundation.py
```

The live test creates UUID-scoped records and deletes only those records. Do not point it at a production database.

## Next slices

1. SQL Server Adapter Tests: complete FakePool/contract tests for all four repositories, including ownership, stale versions and competing updates; then run live SQL Server CRUD/concurrency tests.
2. Elasticsearch History and Memory: implement separate adapters, mappings, migrations and contract tests.
3. Composition Root: construct adapters/providers from configuration and own startup/shutdown lifecycle.
4. Application Services: introduce Conversation Manager and State/Clarification/Approval workflows through contracts.
5. Legacy migration: replace JSON history and Mem0 memory incrementally; migrate RAG independently in Stage 3.

## Verification record

- Repository branch: `architecture/phase-0`
- Data Contract code and focused unit tests were updated in this slice.
- SQL Server FakePool tests were expanded for all four repositories; live SQL Server integration test was added.
- Tests have not been executed by the GitHub repository update operation. Local execution is still required.
