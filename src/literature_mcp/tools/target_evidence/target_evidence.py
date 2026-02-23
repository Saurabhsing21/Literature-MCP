"""Tool for gene-centric literature evidence."""

from typing import Annotated

from pydantic import Field

from literature_mcp.client import get_client
from literature_mcp.model import TargetEvidenceResult


async def collect_literature_target_evidence(
    gene_symbol: Annotated[
        str,
        Field(description="HGNC gene symbol, for example 'EGFR'"),
    ],
    disease_id: Annotated[
        str | None,
        Field(description="Optional disease identifier, for example 'EFO_0000311'"),
    ] = None,
    max_articles: Annotated[
        int,
        Field(description="Maximum number of ranked articles to return", ge=1, le=100),
    ] = 5,
) -> TargetEvidenceResult:
    """Collect ranked literature evidence for a target and optional disease context."""
    return await get_client().collect_target_evidence(
        gene_symbol=gene_symbol,
        disease_id=disease_id,
        max_articles=max_articles,
    )
