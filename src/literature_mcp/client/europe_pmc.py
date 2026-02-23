"""Europe PMC API client with retry and evidence scoring."""

from __future__ import annotations

import asyncio
import random
import re
from typing import Any

import httpx

from literature_mcp.model import (
    ArticleRecord,
    SearchArticlesResult,
    ServiceMetadata,
    TargetEvidenceArticle,
    TargetEvidenceResult,
)
from literature_mcp.settings import settings
from literature_mcp.types import SortOrder


class EuropePMCClient:
    def __init__(self, base_url: str, timeout_s: float, retries: int, max_page_size: int) -> None:
        self.base_url = base_url
        self.timeout_s = timeout_s
        self.retries = retries
        self.max_page_size = max_page_size

    @staticmethod
    def _build_target_query(gene_symbol: str, disease_id: str | None) -> str:
        terms = [f'"{gene_symbol}"']

        if disease_id:
            alt = disease_id.replace("_", ":", 1) if re.match(r"^[A-Za-z]+_\d+$", disease_id) else None
            if alt and alt != disease_id:
                terms.append(f'("{disease_id}" OR "{alt}")')
            else:
                terms.append(f'"{disease_id}"')

        return " AND ".join(terms)

    async def _request_json(self, params: dict[str, Any]) -> dict[str, Any]:
        attempt = 0
        while True:
            try:
                async with httpx.AsyncClient(timeout=self.timeout_s, follow_redirects=True) as client:
                    response = await client.get(self.base_url, params=params)
                response.raise_for_status()
                return response.json()
            except httpx.TimeoutException as exc:
                if attempt >= self.retries:
                    raise TimeoutError(
                        "Europe PMC request timed out. Try reducing page size or retry later."
                    ) from exc
                await asyncio.sleep((0.5 * (2**attempt)) + random.uniform(0, 0.2))
                attempt += 1
            except httpx.HTTPStatusError as exc:
                status = exc.response.status_code
                if status == 429 and attempt < self.retries:
                    await asyncio.sleep((0.8 * (2**attempt)) + random.uniform(0, 0.2))
                    attempt += 1
                    continue
                raise RuntimeError(
                    f"Europe PMC request failed with HTTP {status}. Verify endpoint availability and query syntax."
                ) from exc

    @staticmethod
    def _parse_articles(payload: dict[str, Any]) -> list[ArticleRecord]:
        raw_items = payload.get("resultList", {}).get("result", [])
        records: list[ArticleRecord] = []

        for item in raw_items:
            pub_year = item.get("pubYear")
            if pub_year is not None:
                try:
                    pub_year = int(pub_year)
                except (TypeError, ValueError):
                    pub_year = None

            records.append(
                ArticleRecord(
                    pmid=item.get("pmid"),
                    title=item.get("title"),
                    abstract_text=item.get("abstractText"),
                    journal=item.get("journalTitle"),
                    pub_year=pub_year,
                    cited_by_count=int(item.get("citedByCount") or 0),
                    source=item.get("source"),
                )
            )

        return records

    async def search_articles(
        self,
        query_string: str,
        page_size: int = 10,
        sort: SortOrder = SortOrder.RELEVANCE,
    ) -> SearchArticlesResult:
        clean_query = query_string.strip()
        if not clean_query:
            raise ValueError("query_string must not be empty")

        safe_page_size = max(1, min(page_size, self.max_page_size))
        payload = await self._request_json(
            {
                "query": clean_query,
                "format": "json",
                "pageSize": safe_page_size,
                "resultType": "core",
                "sort": sort.value,
            }
        )

        articles = self._parse_articles(payload)
        total_hits = int(payload.get("hitCount") or len(articles))
        return SearchArticlesResult(
            query=clean_query,
            total_hit_count=total_hits,
            returned_count=len(articles),
            articles=articles,
        )

    async def get_article_by_pmid(self, pmid: str) -> ArticleRecord:
        clean_pmid = pmid.strip()
        if not clean_pmid:
            raise ValueError("pmid must not be empty")

        query = f"EXT_ID:{clean_pmid} AND SRC:MED"
        result = await self.search_articles(query, page_size=1, sort=SortOrder.RELEVANCE)
        if not result.articles:
            raise ValueError(f"No article found for PMID '{clean_pmid}'")
        return result.articles[0]

    async def collect_target_evidence(
        self,
        gene_symbol: str,
        disease_id: str | None,
        max_articles: int = 5,
    ) -> TargetEvidenceResult:
        clean_gene = gene_symbol.strip().upper()
        if not clean_gene:
            raise ValueError("gene_symbol must not be empty")

        safe_max = max(1, min(max_articles, self.max_page_size))
        query = self._build_target_query(clean_gene, disease_id)
        search = await self.search_articles(query, page_size=safe_max, sort=SortOrder.CITED_DESC)

        evidence: list[TargetEvidenceArticle] = []
        total = max(1, search.returned_count)
        for rank, article in enumerate(search.articles, start=1):
            cited = int(article.cited_by_count or 0)
            confidence = min(0.95, 0.5 + min(cited / 200, 0.25) + min((total - rank + 1) / 20, 0.1))
            normalized = min(1.0, 0.4 + min(cited / 150, 0.4) + min((total - rank + 1) / 20, 0.2))
            evidence.append(
                TargetEvidenceArticle(
                    rank=rank,
                    pmid=article.pmid,
                    title=article.title,
                    cited_by_count=cited,
                    normalized_score=round(normalized, 6),
                    confidence=round(confidence, 6),
                    summary=(
                        f"Europe PMC rank {rank}/{total}: {article.title or 'untitled'} "
                        f"(PMID={article.pmid or 'n/a'}, citations={cited})."
                    ),
                )
            )

        return TargetEvidenceResult(
            gene_symbol=clean_gene,
            disease_id=disease_id,
            query=query,
            total_hit_count=search.total_hit_count,
            returned_count=search.returned_count,
            evidence=evidence,
        )

    def get_service_metadata(self) -> ServiceMetadata:
        return ServiceMetadata(
            provider="Europe PMC",
            endpoint=self.base_url,
            timeout_seconds=self.timeout_s,
            retries=self.retries,
            max_page_size=self.max_page_size,
        )


_client: EuropePMCClient | None = None


def get_client() -> EuropePMCClient:
    global _client
    if _client is None:
        _client = EuropePMCClient(
            base_url=settings.europe_pmc_search_url,
            timeout_s=settings.request_timeout_s,
            retries=settings.request_retries,
            max_page_size=settings.max_page_size,
        )
    return _client
