"""CLI entrypoint for Literature MCP."""

import asyncio
import os
import sys
from typing import Annotated

import typer

from literature_mcp import __version__
from literature_mcp.create_server import create_server
from literature_mcp.settings import settings
from literature_mcp.types import TransportType

app = typer.Typer(help=f"Literature MCP server {__version__}")


def _supports_color() -> bool:
    return sys.stderr.isatty() and os.getenv("NO_COLOR") is None and os.getenv("TERM") != "dumb"


def _startup_banner() -> str:
    if _supports_color():
        bold = "\033[1m"
        magenta = "\033[95m"
        cyan = "\033[96m"
        green = "\033[92m"
        reset = "\033[0m"
        return (
            f"{bold}{magenta}Literature MCP{reset}  {cyan}Agent4Target Edition{reset}\n"
            f"{green}Europe PMC evidence retrieval and ranking server{reset}\n"
            f"version: {__version__}"
        )
    return (
        "Literature MCP | Agent4Target Edition\n"
        "Europe PMC evidence retrieval and ranking server\n"
        f"version: {__version__}"
    )


def _version_callback(value: bool) -> None:
    if value:
        typer.echo(f"literature-mcp {__version__}")
        raise typer.Exit


def _list_tools_callback(value: bool) -> None:
    if value:
        server = create_server()
        tools = asyncio.run(server.list_tools())
        for tool in tools:
            description = (tool.description or "").split("\n")[0].strip()
            typer.echo(f"- {tool.name}: {description}")
        raise typer.Exit


@app.callback(invoke_without_command=True)
def root(
    version: Annotated[
        bool | None,
        typer.Option("--version", callback=_version_callback, is_eager=True),
    ] = None,
    list_tools: Annotated[
        bool | None,
        typer.Option("--list-tools", callback=_list_tools_callback, is_eager=True),
    ] = None,
    server_name: Annotated[str | None, typer.Option("--name", help="Server display name")] = settings.server_name,
    transport: Annotated[TransportType | None, typer.Option("--transport", help="Transport type")] = settings.transport,
    http_host: Annotated[str | None, typer.Option("--host", help="HTTP bind host")] = settings.http_host,
    http_port: Annotated[int | None, typer.Option("--port", help="HTTP bind port")] = settings.http_port,
    europe_pmc_search_url: Annotated[
        str | None,
        typer.Option("--search-url", help="Europe PMC search endpoint"),
    ] = settings.europe_pmc_search_url,
    request_timeout_s: Annotated[
        float | None,
        typer.Option("--timeout", help="HTTP request timeout in seconds"),
    ] = settings.request_timeout_s,
    request_retries: Annotated[
        int | None,
        typer.Option("--retries", help="HTTP retry count for transient failures"),
    ] = settings.request_retries,
) -> None:
    typer.echo(_startup_banner(), err=True)

    settings.update(
        server_name=server_name,
        transport=transport,
        http_host=http_host,
        http_port=http_port,
        europe_pmc_search_url=europe_pmc_search_url,
        request_timeout_s=request_timeout_s,
        request_retries=request_retries,
    )

    import literature_mcp.client.europe_pmc as client_module

    client_module._client = None
    server = create_server()

    try:
        if settings.transport == TransportType.HTTP:
            server.run(transport="streamable-http")
        else:
            server.run(transport=settings.transport.value)
    except KeyboardInterrupt:
        pass
    except asyncio.CancelledError:
        pass


def main() -> None:
    app()


if __name__ == "__main__":
    main()
