from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch


import pytest  # type: ignore
from services import URLService, LinkDoesNotExistError, LinkIdentifierTakenError
from models import ShortUrl, OriginalUrl, TextSnippet
from pytest import raises  # type: ignore


def test_link_service_create_text():

    service = URLService()
    result = service.create_resource(
        ShortUrl(
            resource_type=TextSnippet(type="text", content="text to share wow"),
            vanity="newtext",
        )
    )
    assert isinstance(result.resource_type, TextSnippet)
    assert result.resource_type.type == "text"
    assert result.vanity == "newtext"
    assert result.views == 0
    assert result.resource_type.content == "text to share wow"


def test_link_service_create_dupe_id():
    with pytest.raises(LinkIdentifierTakenError) as excinfo:
        service = URLService()
        result = service.create_resource(
            ShortUrl(
                resource_type=TextSnippet(type="text", content="text to share wow"),
                vanity="textsample",
            )
        )
        result1 = service.create_resource(
            ShortUrl(
                resource_type=TextSnippet(type="text", content="text to share wow"),
                vanity="textsample",
            )
        )
    assert str(excinfo.value) == "The link identifier is already in use"


def test_link_service_create_url():

    service = URLService()
    result = service.create_resource(
        ShortUrl(
            resource_type=OriginalUrl(
                type="url",
                content="https://github.com/comp423-25s/ex01-api-design-team_0_72",
            ),
            vanity="newurl",
        )
    )

    assert isinstance(result.resource_type, OriginalUrl)
    assert result.resource_type.type == "url"
    assert result.vanity == "newurl"
    assert result.views == 0
    assert (
        result.resource_type.content
        == "https://github.com/comp423-25s/ex01-api-design-team_0_72"
    )


def test_get_content_text():
    service = URLService()
    result = service.create_resource(
        ShortUrl(
            resource_type=TextSnippet(
                type="text",
                content="text to share wow",
            ),
            vanity="new",
        )
    )
    result, redirect = service.get_resource("new")  # type: ignore

    assert result == "text to share wow"
    assert redirect is False


def test_get_content_not_found():
    with pytest.raises(LinkDoesNotExistError) as excinfo:
        service = URLService()
        service.get_resource("notalinklol")
    assert str(excinfo.value) == "Link does not exist"


def test_get_content_url():
    service = URLService()
    result = service.create_resource(
        ShortUrl(
            resource_type=OriginalUrl(
                type="url",
                content="https://github.com/comp423-25s/ex01-api-design-team_0_72",
            ),
            vanity="urltest",
        )
    )
    result, redirect = service.get_resource("urltest")  # type: ignore

    assert result == "https://github.com/comp423-25s/ex01-api-design-team_0_72"
    assert redirect is True


def test_view_count():
    service = URLService()
    newresource = service.create_resource(
        ShortUrl(
            resource_type=TextSnippet(type="text", content="text to share wow"),
            vanity="mycustomurl",
        )
    )
    assert newresource.views == 0
    service.get_resource(newresource.vanity)
    assert newresource.views == 1
    service.get_resource(newresource.vanity)
    assert newresource.views == 2


def test_resource_expiration_with_mock():
    url_service = URLService()
    resource = ShortUrl(
        resource_type=TextSnippet(type="text", content="text here"),
        vanity="test123",
        expires_in=1,
    )
    # Mock datetime.utcnow to simulate resource creation at a fixed time
    with patch("services.datetime") as mock_datetime:
        mock_datetime.now.return_value = datetime(2025, 2, 17, 12, 0, 0)
        created_resource = url_service.create_resource(resource)

    # Mock datetime.utcnow to simulate passage of time (2 hours later)
    with patch("services.datetime") as mock_datetime:
        mock_datetime.now.return_value = datetime(2025, 2, 17, 14, 0, 0)

    with pytest.raises(LinkDoesNotExistError) as excinfo:
        url_service.get_resource("test123")
        assert str(excinfo.value) == "Link does not exist"


def test_resource_expiration():

    service = URLService()
    result = service.create_resource(
        ShortUrl(
            resource_type=TextSnippet(type="text", content="text to share wow"),
            expires_in=1,
        )
    )
    output = datetime.now() + timedelta(hours=1)

    assert result.expires_at.replace(microsecond=0) == output.replace(microsecond=0)  # type: ignore


def test_random_generator():
    service = URLService()
    first = service.create_resource(
        ShortUrl(resource_type=TextSnippet(type="text", content="text to share wow"))
    )
    second = service.create_resource(
        ShortUrl(
            resource_type=TextSnippet(type="text", content="text to share again wow")
        )
    )
