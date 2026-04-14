from urllib.parse import quote

from fastapi import status


def test_root_redirect(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == status.HTTP_307_TEMPORARY_REDIRECT
    assert response.headers["location"] == "/static/index.html"


def test_get_activities(client):
    response = client.get("/activities")

    assert response.status_code == status.HTTP_200_OK
    assert isinstance(response.json(), dict)
    assert "Chess Club" in response.json()


def test_signup_for_activity(client):
    email = "newstudent@mergington.edu"
    activity_name = "Chess Club"
    response = client.post(
        f"/activities/{quote(activity_name, safe='')}/signup",
        params={"email": email},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "message": f"Signed up {email} for {activity_name}"
    }

    participants = client.get("/activities").json()[activity_name]["participants"]
    assert email in participants


def test_signup_for_missing_activity(client):
    response = client.post(
        "/activities/Nonexistent%20Club/signup",
        params={"email": "missing@mergington.edu"},
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == "Activity not found"


def test_signup_already_registered(client):
    activity_name = "Programming Class"
    email = "emma@mergington.edu"
    response = client.post(
        f"/activities/{quote(activity_name, safe='')}/signup",
        params={"email": email},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["detail"] == "Student already signed up"


def test_unregister_from_activity(client):
    activity_name = "Basketball"
    email = "james@mergington.edu"
    response = client.delete(
        f"/activities/{quote(activity_name, safe='')}/unregister",
        params={"email": email},
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {
        "message": f"Unregistered {email} from {activity_name}"
    }

    participants = client.get("/activities").json()[activity_name]["participants"]
    assert email not in participants


def test_unregister_missing_activity(client):
    response = client.delete(
        "/activities/Nonexistent%20Club/unregister",
        params={"email": "missing@mergington.edu"},
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == "Activity not found"


def test_unregister_when_not_signed_up(client):
    activity_name = "Gym Class"
    email = "notregistered@mergington.edu"
    response = client.delete(
        f"/activities/{quote(activity_name, safe='')}/unregister",
        params={"email": email},
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["detail"] == "Student not signed up for this activity"
