import pytest

from literature_mcp.model import ArticleRecord, SearchArticlesResult, ServiceMetadata, TargetEvidenceResult
from literature_mcp.tools import (
    collect_literature_target_evidence,
    get_literature_article_by_pmid,
    get_literature_service_metadata,
    search_literature_articles,
)


@pytest.mark.asyncio
async def test_search_tool(monkeypatch: pytest.MonkeyPatch) -> None:
    class StubClient:
        async def search_articles(self, query_string, page_size, sort):
            return SearchArticlesResult(query=query_string, total_hit_count=1, returned_count=1, articles=[])

    monkeypatch.setattr("literature_mcp.tools.search.search.get_client", lambda: StubClient())
    result = await search_literature_articles(query_string="EGFR", page_size=5)
    assert result.total_hit_count == 1


@pytest.mark.asyncio
async def test_target_evidence_tool(monkeypatch: pytest.MonkeyPatch) -> None:
    class StubClient:
        async def collect_target_evidence(self, gene_symbol, disease_id, max_articles):
            return TargetEvidenceResult(
                gene_symbol=gene_symbol,
                disease_id=disease_id,
                query='"EGFR"',
                total_hit_count=0,
                returned_count=0,
                evidence=[],
            )

    monkeypatch.setattr("literature_mcp.tools.target_evidence.target_evidence.get_client", lambda: StubClient())
    result = await collect_literature_target_evidence(gene_symbol="EGFR", disease_id=None, max_articles=5)
    assert result.gene_symbol == "EGFR"


@pytest.mark.asyncio
async def test_article_tool(monkeypatch: pytest.MonkeyPatch) -> None:
    class StubClient:
        async def get_article_by_pmid(self, pmid):
            return ArticleRecord(pmid=pmid, title="Demo")

    monkeypatch.setattr("literature_mcp.tools.article.article.get_client", lambda: StubClient())
    result = await get_literature_article_by_pmid(pmid="123")
    assert result.pmid == "123"


@pytest.mark.asyncio
async def test_service_tool(monkeypatch: pytest.MonkeyPatch) -> None:
    class StubClient:
        def get_service_metadata(self):
            return ServiceMetadata(provider="Europe PMC", endpoint="https://x", timeout_seconds=10, retries=1, max_page_size=100)

    monkeypatch.setattr("literature_mcp.tools.service.service.get_client", lambda: StubClient())
    result = await get_literature_service_metadata()
    assert result.provider == "Europe PMC"
