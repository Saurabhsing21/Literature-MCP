"""Server setup and tool registration."""

from importlib import resources

from mcp.server.fastmcp import FastMCP

from literature_mcp.settings import settings
from literature_mcp.tools import (
    collect_literature_target_evidence,
    get_literature_article_by_pmid,
    get_literature_service_metadata,
    search_literature_articles,
)


def _read_text(path: str) -> str:
    return resources.files("literature_mcp").joinpath(path).read_text(encoding="utf-8")


def create_server() -> FastMCP:
    mcp = FastMCP(
        name=settings.server_name,
        host=settings.http_host,
        port=settings.http_port,
    )

    common_annotations = {
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": True,
    }

    mcp.tool(
        name="search_literature_articles",
        description=_read_text("tools/search/description.txt"),
        annotations=common_annotations,
    )(search_literature_articles)

    mcp.tool(
        name="collect_literature_target_evidence",
        description=_read_text("tools/target_evidence/description.txt"),
        annotations=common_annotations,
    )(collect_literature_target_evidence)

    mcp.tool(
        name="get_literature_article_by_pmid",
        description=_read_text("tools/article/description.txt"),
        annotations=common_annotations,
    )(get_literature_article_by_pmid)

    mcp.tool(
        name="get_literature_service_metadata",
        description=_read_text("tools/service/description.txt"),
        annotations=common_annotations,
    )(get_literature_service_metadata)

    return mcp
