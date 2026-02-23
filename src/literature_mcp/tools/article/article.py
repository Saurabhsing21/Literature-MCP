"""Tool for PMID lookup."""

from typing import Annotated

from pydantic import Field

from literature_mcp.client import get_client
from literature_mcp.model import ArticleRecord


async def get_literature_article_by_pmid(
    pmid: Annotated[
        str,
        Field(description="PubMed identifier, e.g. '12345678'"),
    ],
) -> ArticleRecord:
    """Fetch a single article by PMID from Europe PMC."""
    return await get_client().get_article_by_pmid(pmid=pmid)
