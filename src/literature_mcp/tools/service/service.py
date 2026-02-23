"""Tool for service metadata."""

from literature_mcp.client import get_client
from literature_mcp.model import ServiceMetadata


async def get_literature_service_metadata() -> ServiceMetadata:
    """Return endpoint and client settings."""
    return get_client().get_service_metadata()
