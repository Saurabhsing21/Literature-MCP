"""Runtime settings for Literature MCP."""

from typing import Any

from pydantic_settings import BaseSettings, SettingsConfigDict

from literature_mcp.types import TransportType


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="LITERATURE_MCP_", frozen=False, validate_assignment=True)

    server_name: str = "Model Context Protocol server for literature evidence"
    transport: TransportType = TransportType.HTTP
    http_host: str = "localhost"
    http_port: int = 8002

    europe_pmc_search_url: str = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
    request_timeout_s: float = 20.0
    request_retries: int = 2
    max_page_size: int = 100

    def update(self, **kwargs: Any) -> None:
        for key, value in kwargs.items():
            if key in Settings.model_fields and value is not None:
                setattr(self, key, value)


settings = Settings()
