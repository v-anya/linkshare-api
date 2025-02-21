from datetime import datetime, timedelta
from random import choices
import string
from models import TextSnippet, OriginalUrl, ShortUrl


class LinkDoesNotExistError(Exception):
    pass


class LinkIdentifierTakenError(Exception):
    pass


urls_db = {}


class URLService:

    def generate_id(self) -> str:
        """Generate a random 8-character alphanumeric string for the URL ID."""
        return "".join(choices(string.ascii_uppercase + string.digits, k=8))

    def create_resource(self, resource: ShortUrl):
        """Create and store a short URL or text snippet."""
        if resource.vanity == "":
            resource.vanity = self.generate_id()
            resource_id = resource.vanity
        else:
            resource_id = resource.vanity

        if resource_id in urls_db:
            raise LinkIdentifierTakenError("The link identifier is already in use")

        # output.replace(microsecond=0)
        if resource.expires_in:
            resource.expires_at = None
            output = datetime.now() + timedelta(hours=resource.expires_in)
            resource.expires_at = output

        urls_db[resource_id] = resource

        return resource

    def get_resource(self, resource_id: str):
        """Retrieve a resource or return an error if not found or expired."""
        if resource_id not in urls_db:
            raise LinkDoesNotExistError("Link does not exist")

        urls_db[resource_id].views += 1
        isLink = False
        if (
            urls_db[resource_id].expires_at
            and urls_db[resource_id].expires_at <= datetime.now()
        ):
            del urls_db[resource_id]  # Remove expired resource
            raise LinkDoesNotExistError

        if isinstance(urls_db[resource_id].resource_type, OriginalUrl):
            isLink = True
            return urls_db[resource_id].resource_type.content, isLink
        elif isinstance(urls_db[resource_id].resource_type, TextSnippet):
            return (urls_db[resource_id].resource_type.content, isLink)

    def update_resource(self, resource_id: str, update: ShortUrl):
        if resource_id not in urls_db:
            raise LinkDoesNotExistError
        urls_db[resource_id] = update
        return update

    def get_list(self, type: str, views: int) -> dict[str, ShortUrl]:
        list = {}
        for resource_id in urls_db:
            if (urls_db[resource_id].views >= views) or (
                type != "" and urls_db[resource_id].resource_type.type == type
            ):
                list[resource_id] = urls_db[resource_id]
        return list

    def delete_resource(self, resource_id: str) -> dict[str, str]:
        """Delete a resource from the database."""
        if resource_id not in urls_db:
            raise LinkDoesNotExistError
        del urls_db[resource_id]
        return {"message": "Resource deleted"}
