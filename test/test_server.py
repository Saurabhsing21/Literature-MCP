import pytest

from literature_mcp.create_server import create_server
from literature_mcp.server import mcp


def test_server_created() -> None:
    server = create_server()
    assert server is not None


def test_server_module_instance_exists() -> None:
    assert mcp is not None


@pytest.mark.asyncio
async def test_all_tools_are_readonly() -> None:
    server = create_server()
    tools = await server.list_tools()

    assert len(tools) == 4
    for tool in tools:
        assert tool.annotations is not None
        assert tool.annotations.readOnlyHint is True
