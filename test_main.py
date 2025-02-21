from datetime import datetime
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_post_route_integration_url():
    """Test that the post / endpoint handles link creation correctly."""
    response = client.post(
        "/",
        json={
            "resource_type": {
                "type": "text",
                "content": "https://www.youtube.com/",
            },
            "vanity": "van",
            "expires_in": "10",
            "expires_at": None,
            "views": 0,
        },
    )

    # Verify HTTP-level details
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/plain; charset=utf-8"

    # Verify response structure
    assert response.text == "http://testserver/van"


def test_post_route_integration_text():
    """Test that the post / endpoint handles link creation correctly."""
    response = client.post(
        "/",
        json={
            "resource_type": {
                "type": "text",
                "content": "https://www.youtube.com/",
            },
            "vanity": "van1",
            "expires_in": "10",
            "expires_at": None,
            "views": 0,
        },
    )

    # Verify HTTP-level details
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/plain; charset=utf-8"

    # Verify response structure
    assert response.text == "http://testserver/van1"


def test_post_route_integration_dupe_id():
    client.post(
        "/",
        json={
            "resource_type": {
                "type": "text",
                "content": "git is a command line tool to aid with version control",
            },
            "vanity": "textsample",
        },
    )
    response = client.post(
        "/",
        json={
            "resource_type": {
                "type": "text",
                "content": "git is a command line tool to aid with version control",
            },
            "vanity": "textsample",
        },
    )

    # Verify HTTP-level details
    assert response.status_code == 409


def test_get_route_integration_text():
    """Test that the get /{resource_id} endpoint handles text access correctly."""
    client.post(
        "/",
        json={
            "resource_type": {
                "type": "text",
                "content": "text to share wow",
            },
            "vanity": "gettext",
        },
    )
    response = client.get("/gettext")

    # Verify HTTP-level details
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/plain; charset=utf-8"

    assert response.text == "text to share wow"


def test_get_route_integration_url():
    """Test that the get /{vanity} endpoint handles url access correctly."""
    client.post(
        "/",
        json={
            "resource_type": {
                "type": "url",
                "content": "https://github.com/comp423-25s/ex01-api-design-team_0_72",
            },
            "vanity": "urlsample",
        },
    )
    response = client.get("/urlsample", follow_redirects=False)

    # Verify HTTP-level details
    assert "location" in response.headers
    assert response.status_code == 302
    assert (
        response.headers["location"]
        == "https://github.com/comp423-25s/ex01-api-design-team_0_72"
    )


def test_get_route_integration_not_found():
    """Test that the get /{vanity} endpoint handles  not found errors correctly."""
    response = client.get("/notreallol")

    # Verify HTTP-level details
    assert response.status_code == 404
