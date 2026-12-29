import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def activity_record(monkeypatch):
    name = "Test Activity"
    activity = {
        "description": "Activity used by API tests",
        "schedule": "Mondays",
        "max_participants": 10,
        "participants": [],
    }
    monkeypatch.setitem(activities, name, activity)
    return name, activity


def test_get_activities_returns_activity(client, activity_record):
    # Arrange
    activity_name, activity = activity_record

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json()[activity_name] == activity


def test_signup_adds_participant(client, activity_record):
    # Arrange
    activity_name, activity = activity_record
    email = "student@mergington.edu"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )
    activities_response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert email in activity["participants"]
    assert email in activities_response.json()[activity_name]["participants"]


def test_signup_rejects_duplicate_participant(client, activity_record):
    # Arrange
    activity_name, activity = activity_record
    email = "student@mergington.edu"
    activity["participants"].append(email)

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert activity["participants"] == [email]


def test_signup_rejects_unknown_activity(client):
    # Arrange
    email = "student@mergington.edu"

    # Act
    response = client.post(
        "/activities/Unknown%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404


def test_unregister_removes_participant(client, activity_record):
    # Arrange
    activity_name, activity = activity_record
    email = "student@mergington.edu"
    activity["participants"].append(email)

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )
    activities_response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert email not in activity["participants"]
    assert email not in activities_response.json()[activity_name]["participants"]


def test_unregister_rejects_unknown_participant(client, activity_record):
    # Arrange
    activity_name, activity = activity_record
    email = "student@mergington.edu"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert activity["participants"] == []


def test_unregister_rejects_unknown_activity(client):
    # Arrange
    email = "student@mergington.edu"

    # Act
    response = client.delete(
        "/activities/Unknown%20Activity/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
