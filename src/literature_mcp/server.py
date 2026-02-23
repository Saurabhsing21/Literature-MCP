"""FastMCP module entrypoint."""

from mcp.server.fastmcp import FastMCP

from literature_mcp.create_server import create_server

mcp: FastMCP = create_server()
