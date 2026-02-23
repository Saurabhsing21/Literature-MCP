# Literature MCP Project Plan

## Goal
Publish `literature-mcp` as a stable, open-source MCP server for Europe PMC literature retrieval and target-centric evidence ranking.

## Version Roadmap

### v0.1.0 (Current MVP)
- Scope:
  - `search_literature_articles`
  - `collect_literature_target_evidence`
  - `get_literature_article_by_pmid`
  - `get_literature_service_metadata`
- Quality bar:
  - Mocked API tests passing
  - CLI tool discovery working
  - Docker image and CI/release workflows in place

### v0.2.0 (Query Safety + Clarity)
- Add stronger query validation and improved error hints for bad syntax.
- Add explicit guidance in tool messages for empty/low-signal result sets.
- Add normalization for common biomedical query patterns.

### v0.3.0 (Evidence Quality)
- Add optional configurable scoring profile for article ranking.
- Add evidence explanation fields (why article ranked high).
- Add optional recency-aware scoring mode.

### v0.4.0 (Reliability)
- Add response schema guards for upstream payload drift.
- Add retry/backoff tuning by error class.
- Add integration tests against live Europe PMC endpoint behind opt-in marker.

### v0.5.0 (Release Hardening)
- Add TestPyPI promotion step and signed package verification.
- Add Python version matrix tests and dependency pinning policy.
- Add reproducible smoke test script for MCP clients.

### v1.0.0 (Production GA)
- Freeze public tool contracts and semantics.
- Publish long-term support and versioning policy.
- Add migration notes for any pre-1.0 behavior changes.
- Validate compatibility with at least two MCP clients in CI.

## Release Checklist (Every Tag)
1. Run `ruff` and all tests.
2. Run `--list-tools` and verify descriptions.
3. Validate README quick-start from clean environment.
4. Confirm Docker image boots and responds.
5. Tag release (`vX.Y.Z`) and verify PyPI/GHCR publication.
