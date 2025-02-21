from datetime import datetime
from random import choices
from typing import Annotated, Literal, Optional, Union
from pydantic import BaseModel, Field
import string


class TextSnippet(BaseModel):
    type: Literal["text"] = Field(
        description="Type identifier for text snippets for identification purposes.",
        examples=["text"],
    )
    content: Annotated[
        str,
        Field(
            description="This will be the text that is passed on via URL",
            examples=["This is a string", "You tryna get pipelined? (CS rizz?)"],
        ),
    ]


class OriginalUrl(BaseModel):
    type: Literal["url"] = Field(
        description="Type identifier for hidden url resources.", examples=["url"]
    )
    content: Annotated[
        str,
        Field(
            description="Original URL the resource redirects to.",
            examples=[
                "https://www.youtube.com/",
                "https://www.outlook.com/",
            ],
        ),
    ]


class ShortUrl(BaseModel):
    resource_type: TextSnippet | OriginalUrl = Field(
        description="Type identifier for the longer url needed to be shortened.",
        examples=[
            OriginalUrl(type="url", content="https://www.youtube.com"),
            TextSnippet(type="text", content="example text"),
        ],
        discriminator="type",
    )
    vanity: Annotated[
        str,
        Field(
            min_length=0,
            max_length=30,
            description="Optional custom name for the resource URL.",
            examples=["my-custom-link"],
        ),
    ] = "".join(choices(string.ascii_uppercase + string.digits, k=8))
    expires_in: Annotated[
        int | None,
        Field(
            None,
            description="Expiration time in hours",
            examples=[1, 10],
        ),
    ] = None
    expires_at: Annotated[
        datetime | None, Field(description="datetime for expiration date and time")
    ] = None  # New field to store exact expiration time
    views: Annotated[int, Field(description="Number of Views.", examples=[0, 3, 4])] = 0
