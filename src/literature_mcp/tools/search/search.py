"""Tool for generic literature search."""

from typing import Annotated

from pydantic import Field

from literature_mcp.client import get_client
from literature_mcp.model import SearchArticlesResult
from literature_mcp.types import SortOrder


async def search_literature_articles(
    query_string: Annotated[
        str,
        Field(description="Europe PMC query string, e.g. '\"EGFR\" AND lung cancer'"),
    ],
    page_size: Annotated[
        int,
        Field(description="Number of articles to return", ge=1, le=100),
    ] = 10,
    sort: Annotated[
        SortOrder,
        Field(description="Sort mode: relevance, cited, or publication date"),
    ] = SortOrder.RELEVANCE,
) -> SearchArticlesResult:
    """Search Europe PMC using a free-form query."""
    return await get_client().search_articles(query_string=query_string, page_size=page_size, sort=sort)
