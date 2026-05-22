import copy
import pytest
from httpx import AsyncClient, ASGITransport
from src.app import app, activities


@pytest.mark.asyncio
async def test_get_activities_returns_list_and_isolation():
    # Arrange
    snapshot = copy.deepcopy(activities)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Act
        resp = await client.get("/activities")

        # Assert
        assert resp.status_code == 200
        data = resp.json()
        assert isinstance(data, dict)
        assert "Chess Club" in data

    # Restore (isolate global state)
    activities.clear()
    activities.update(snapshot)


@pytest.mark.asyncio
async def test_signup_and_remove_participant_AAA():
    # Arrange
    snapshot = copy.deepcopy(activities)
    activity = "Swimming Club"
    test_email = "ci-test-user@example.com"

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Act: sign up the test user
        signup = await client.post(f"/activities/{activity}/signup", params={"email": test_email})

        # Assert signup succeeded and in-memory state updated
        assert signup.status_code == 200
        assert test_email in activities[activity]["participants"]

        # Act: remove the participant
        remove = await client.delete(f"/activities/{activity}/participants", params={"email": test_email})

        # Assert removal succeeded and state restored
        assert remove.status_code == 200
        assert test_email not in activities[activity]["participants"]

    # Restore global state
    activities.clear()
    activities.update(snapshot)
