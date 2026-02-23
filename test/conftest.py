import pytest


@pytest.fixture(autouse=True)
def reset_client_singleton() -> None:
    import literature_mcp.client.europe_pmc as module

    module._client = None
    yield
    module._client = None
