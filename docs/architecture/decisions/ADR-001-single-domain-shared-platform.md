# ADR-001: Single-Domain Product on a Shared AI Platform

- Status: Accepted
- Date: 2026-12-01
- Decision scope: Phase 0 architecture

## Context
The product must be reusable across industries (for example, distribution ERP and insurance). Each shipped installation/version is dedicated to one business domain. Within that domain, users can work across multiple business capabilities (for example, purchasing, sales, marketing, and inventory in distribution). The product is also intended to be offered to multiple companies in different industries.

## Decision
1. Build one domain-agnostic Shared AI Core.
2. Each installation activates exactly one Domain Package.
3. A Domain Package can expose multiple Business Capabilities.
4. Business Capabilities are modules/tool groups/workflow and knowledge boundaries, not independent LLM agents by default.
5. A single central Orchestrator handles conversations and planning within the active domain.
6. All tools pass through shared Tool Registry, Plan Validation, policy checks, and Executor.
7. Domain-specific vocabulary, business rules, tool definitions, workflows, knowledge configuration, and evaluation datasets live in the Domain Package.
8. MCP is an Integration/Provider option, not a dependency of the Core.
9. Adding a new industry should primarily require a new Domain Package and its Provider adapters, not industry-specific branches in Core.
10. Multi-tenant runtime, authentication/authorization, ERP identity integration, and deployment design are future concerns and are not implemented in this phase.

## Consequences
### Positive
- Core logic is reused across industry-specific product versions.
- Each installation has a clear and testable domain boundary.
- Multiple capabilities can be supported without multiplying agents.
- Domain-specific quality can be measured with independent evaluation datasets.
- Provider technologies can change without rewriting domain workflows or Core.

### Trade-offs
- Domain Package contracts and compatibility/versioning must be designed carefully.
- Cross-domain requests are out of scope for a single-domain installation and should receive a clear unsupported-scope response.
- A new industry still requires domain expertise, tool mapping, knowledge curation, and evaluation; changing MCP endpoints and documents alone is not sufficient.

## Related decisions
- PostgreSQL is the transactional persistence choice for conversations, state, approvals, and structured memory.
- Chroma remains the vector store baseline; replacement requires benchmark evidence.
- Start with one Orchestrator; specialist agents may be introduced only when evaluation demonstrates a concrete benefit.
