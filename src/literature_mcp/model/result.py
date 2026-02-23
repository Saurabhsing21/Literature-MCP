"""Pydantic models used by literature tools."""

from pydantic import BaseModel, Field


class ArticleRecord(BaseModel):
    pmid: str | None = None
    title: str | None = None
    abstract_text: str | None = None
    journal: str | None = None
    pub_year: int | None = None
    cited_by_count: int = 0
    source: str | None = None


class SearchArticlesResult(BaseModel):
    query: str
    total_hit_count: int
    returned_count: int
    articles: list[ArticleRecord]


class TargetEvidenceArticle(BaseModel):
    rank: int
    pmid: str | None = None
    title: str | None = None
    cited_by_count: int = 0
    normalized_score: float = Field(ge=0.0, le=1.0)
    confidence: float = Field(ge=0.0, le=1.0)
    summary: str


class TargetEvidenceResult(BaseModel):
    gene_symbol: str
    disease_id: str | None = None
    query: str
    total_hit_count: int
    returned_count: int
    evidence: list[TargetEvidenceArticle]


class ServiceMetadata(BaseModel):
    provider: str
    endpoint: str
    timeout_seconds: float
    retries: int
    max_page_size: int
