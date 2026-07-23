import urllib.parse


def test_get_activities_structure(client):
    # Arrange: nothing explicit (server seeded)

    # Act
    res = client.get("/activities")

    # Assert
    assert res.status_code == 200
    data = res.json()
    assert isinstance(data, dict)
    # Check a known activity and fields
    assert "Chess Club" in data
    chess = data["Chess Club"]
    assert "description" in chess
    assert "schedule" in chess
    assert "max_participants" in chess
    assert "participants" in chess


def test_signup_success_and_reflected_in_get(client):
    # Arrange
    activity = "Programming Class"
    email = "test_student@example.com"

    # Act
    res = client.post(f"/activities/{urllib.parse.quote(activity)}/signup?email={urllib.parse.quote(email)}")

    # Assert
    assert res.status_code == 200
    assert email in res.json().get("message", "")

    # Verify via GET that participant was added
    get_res = client.get("/activities")
    assert get_res.status_code == 200
    participants = get_res.json()[activity]["participants"]
    assert email in participants


def test_signup_duplicate_returns_400(client):
    # Arrange
    activity = "Chess Club"
    email = "dup_student@example.com"

    # First signup
    first = client.post(f"/activities/{urllib.parse.quote(activity)}/signup?email={urllib.parse.quote(email)}")
    assert first.status_code == 200

    # Act: second signup (duplicate)
    second = client.post(f"/activities/{urllib.parse.quote(activity)}/signup?email={urllib.parse.quote(email)}")

    # Assert
    assert second.status_code == 400
    body = second.json()
    assert "already" in body.get("detail", "").lower() or "already" in body.get("message", "").lower()


def test_remove_participant_success(client):
    # Arrange
    activity = "Math Olympiad Prep"
    email = "removable_student@example.com"
    # ensure present
    signup = client.post(f"/activities/{urllib.parse.quote(activity)}/signup?email={urllib.parse.quote(email)}")
    assert signup.status_code == 200

    # Act: remove
    res = client.delete(f"/activities/{urllib.parse.quote(activity)}/participants?email={urllib.parse.quote(email)}")

    # Assert
    assert res.status_code == 200
    assert "Removed" in res.json().get("message", "")

    # Verify via GET that participant was removed
    get_res = client.get("/activities")
    assert get_res.status_code == 200
    participants = get_res.json()[activity]["participants"]
    assert email not in participants


def test_remove_nonexistent_participant_returns_404(client):
    # Arrange
    activity = "Gym Class"
    email = "no_such_student@example.com"

    # Act
    res = client.delete(f"/activities/{urllib.parse.quote(activity)}/participants?email={urllib.parse.quote(email)}")

    # Assert
    assert res.status_code == 404
    body = res.json()
    assert "not found" in body.get("detail", "").lower()
