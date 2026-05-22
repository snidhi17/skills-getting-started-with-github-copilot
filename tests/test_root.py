import pytest
from httpx import AsyncClient, ASGITransport
from src.app import app


@pytest.mark.asyncio
async def test_get_root_redirects_to_static_index():
    # Arrange: use ASGI test client
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Act: request root
        resp = await client.get("/")

        # Assert: root should redirect to the static index
        assert resp.status_code == 307
        assert resp.headers.get("location") == "/static/index.html"
