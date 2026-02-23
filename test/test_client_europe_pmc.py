import pytest

from literature_mcp.client.europe_pmc import EuropePMCClient
from literature_mcp.types import SortOrder


@pytest.fixture
def client() -> EuropePMCClient:
    return EuropePMCClient(
        base_url="https://example.org/search",
        timeout_s=10.0,
        retries=1,
        max_page_size=100,
    )


def test_build_target_query_formats_ontology_id(client: EuropePMCClient) -> None:
    query = client._build_target_query("EGFR", "EFO_0000311")
    assert query == '"EGFR" AND ("EFO_0000311" OR "EFO:0000311")'


@pytest.mark.asyncio
async def test_search_articles_parses_response(monkeypatch: pytest.MonkeyPatch, client: EuropePMCClient) -> None:
    async def fake_request_json(_params):
        return {
            "hitCount": 2,
            "resultList": {
                "result": [
                    {
                        "pmid": "123",
                        "title": "EGFR in cancer",
                        "journalTitle": "Nature",
                        "pubYear": "2022",
                        "citedByCount": "12",
                        "source": "MED",
                    },
                    {
                        "pmid": "456",
                        "title": "BRAF signaling",
                        "journalTitle": "Cell",
                        "pubYear": "2021",
                        "citedByCount": "5",
                        "source": "MED",
                    },
                ]
            },
        }

    monkeypatch.setattr(client, "_request_json", fake_request_json)

    result = await client.search_articles("EGFR", page_size=2, sort=SortOrder.RELEVANCE)

    assert result.total_hit_count == 2
    assert result.returned_count == 2
    assert result.articles[0].pmid == "123"
    assert result.articles[0].cited_by_count == 12


@pytest.mark.asyncio
async def test_collect_target_evidence_scoring(monkeypatch: pytest.MonkeyPatch, client: EuropePMCClient) -> None:
    async def fake_request_json(_params):
        return {
            "hitCount": 1,
            "resultList": {
                "result": [
                    {
                        "pmid": "987",
                        "title": "KRAS dependency paper",
                        "journalTitle": "Science",
                        "pubYear": "2020",
                        "citedByCount": "40",
                        "source": "MED",
                    }
                ]
            },
        }

    monkeypatch.setattr(client, "_request_json", fake_request_json)

    result = await client.collect_target_evidence("KRAS", "EFO_0000311", max_articles=5)

    assert result.gene_symbol == "KRAS"
    assert result.returned_count == 1
    assert result.evidence[0].pmid == "987"
    assert 0.0 <= result.evidence[0].normalized_score <= 1.0
    assert 0.0 <= result.evidence[0].confidence <= 1.0


@pytest.mark.asyncio
async def test_get_article_by_pmid_not_found(monkeypatch: pytest.MonkeyPatch, client: EuropePMCClient) -> None:
    async def fake_request_json(_params):
        return {"hitCount": 0, "resultList": {"result": []}}

    monkeypatch.setattr(client, "_request_json", fake_request_json)

    with pytest.raises(ValueError, match="No article found"):
        await client.get_article_by_pmid("999999")
