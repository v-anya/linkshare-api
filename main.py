"""FastAPI main entrypoint file."""

from datetime import datetime
import string
from fastapi import Depends, FastAPI, HTTPException, Path, Query, Body, Request
from typing import Annotated, Literal, TypeAlias, Union
from fastapi.responses import PlainTextResponse, RedirectResponse
from pydantic import BaseModel, Field
from random import choices
from models import OriginalUrl, ShortUrl, TextSnippet
from services import LinkDoesNotExistError, LinkIdentifierTakenError, URLService
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title="EX01 API Design",
    contact={
        "name": "Siddhant Saxena, Anya Vourakis",
        "url": "https://github.com/comp423-25s/ex01-api-design-team_0_72",
    },
    description="""
## Introduction

This is an API design that lets the users use custom shortened URLs to share links or text snippets.
""",
    openapi_tags=[
        {"name": "Sue", "description": "Sue Sharer's API Endpoints"},
        {"name": "Cai", "description": "Cai Clicker's API Endpoints"},
        {"name": "Amy", "description": "Amy Admin's API Endpoints"},
    ],
)

# Add CORS middleware to allow requests from any origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

URLServiceDI: TypeAlias = Annotated[URLService, Depends()]

# TODO: Add routes here.


@app.post(
    "/",
    summary="Create text sharing or shortened URL",
    description="Create a url to share text or redirect to a different link.",
    responses={
        201: {"description": "Sucessfully Created URL"},
        409: {"description": "Custom URL is already in use."},
        422: {"description": "Invalid data  provided."},
        404: {"description": "Not Found"},
    },
    tags=["Sue"],
)
def create_resource(
    linkservice: URLServiceDI,
    fastapi_request: Request,
    resource: Annotated[
        ShortUrl,
        Body(
            description="Creates either text or url to be shortned",
            openapi_examples={
                "COMP 423 example 1 default": {
                    "summary": "COMP 423- fastapi Ex 1 default",
                    "description": "Sample resource",
                    "value": {
                        "resource_type": {
                            "type": "url",
                            "content": "https://www.youtube.com/",
                        },
                        "vanity": "",
                        "expires_in": "10",
                        "expires_at": datetime.now(),
                        "views": 0,
                    },
                },
                "Custom Link": {
                    "summary": "COMP 423- fastapi Ex 1 custom",
                    "description": "Sample resource",
                    "value": {
                        "resource_type": {
                            "type": "url",
                            "content": "original url",
                        },
                        "vanity": "custom-link-name",
                        "expires_in": "10",
                        "views": 0,
                    },
                },
            },
        ),
    ],
):

    try:
        resource1 = linkservice.create_resource(resource)  # type: ignore
        return PlainTextResponse(f"{fastapi_request.base_url}{resource1.vanity}")
    except LinkIdentifierTakenError:
        raise HTTPException(status_code=409, detail="This custom URL is taken.")


@app.get(
    "/{resource_id}",
    summary="Retrieve a text snippet or redirect a shortened URL",
    tags=["Cai"],
)
# wip
def get_resource(linkservice: URLServiceDI, resource_id: str):
    try:
        content, isLink = linkservice.get_resource(resource_id)  # type: ignore
        if isLink:
            return RedirectResponse(url=content, status_code=302)
        else:
            return PlainTextResponse(content)
    except LinkDoesNotExistError:
        raise HTTPException(status_code=404, detail="No resource found with given URL")


@app.get("/", summary="List all active resources based on type", tags=["Amy"])
def search_items_type(
    linkservice: URLServiceDI,
    type: Annotated[
        str,
        Query(description="Enter type of shortned URL", examples=["URL", "Text"]),
    ] = "",
    Views: Annotated[
        int,
        Query(
            ge=0,
            description="Enter number of views of shortned URL",
            examples=["1"],
        ),
    ] = 0,  # Default value is empty string
):
    try:
        return linkservice.get_list(type, Views)
    except LinkDoesNotExistError:
        raise HTTPException(status_code=404, detail="No resource found with given URL.")


@app.put(
    "/{resource_id}",
    summary="Update text sharing or shortened URL",
    description="Update a url to share text or redirect to a different link.",
    responses={
        201: {"description": "Sucessfully Created URL"},
        409: {"description": "Custom URL is already in use."},
        422: {"description": "Invalid data  provided."},
        404: {"description": "Not Found"},
    },
    tags=["Amy"],
)
def update_resource(
    linkservice: URLServiceDI,
    fastapi_request: Request,
    resource_id: str,
    resource: Annotated[
        ShortUrl,
        Body(
            description="Creates either text or url to be shortned",
            openapi_examples={
                "Custom Link": {
                    "summary": "COMP 423- fastapi ex 1 custom",
                    "description": "Sample resource",
                    "value": {
                        "resource_type": {
                            "type": "url",
                            "content": "original url",
                        },
                        "vanity": "custom-link-name",
                        "expires_in": "10",
                        "views": 0,
                    },
                }
            },
        ),
    ],
):
    try:
        resource1 = linkservice.update_resource(resource_id, resource)  # type: ignore
        return f"{fastapi_request.base_url}{resource1.vanity}"
    except LinkDoesNotExistError:
        raise HTTPException(status_code=404, detail="This url does not exist")


@app.delete("/{resource_id}", summary="Delete a resource", tags=["Amy"])
def delete_resource(linkservice: URLServiceDI, resource_id: str):
    try:
        linkservice.delete_resource(resource_id)
    except LinkDoesNotExistError:
        raise HTTPException(status_code=404, detail="No resource found with given URL.")
