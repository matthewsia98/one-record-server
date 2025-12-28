"""
https://iata-cargo.github.io/ONE-Record/stable/API-Security/server-information/
"""

import orjson
import pyld
from fastapi import APIRouter, Header, Request, Response, status
from pydantic import AnyUrl
from rdflib import URIRef

from app.models.error import Error
from app.models.organization import Organization
from app.models.server_information import ServerInformation
from app.namespaces import API, CARGO
from app.utils.rdf import SUPPORTED_MIMETYPES, get_mime_type_from_accept_header

router = APIRouter()

SERVER_INFORMATION_RESPONSE_HEADERS = {
    "Content-Type": {
        "description": "The content type that is contained with the HTTP body.",
        "schema": {
            "type": "string",
            "example": "application/ld+json",
        },
    },
    "Content-Language": {
        "description": "Describes the language(s) for which the requested resource is intended.",
        "schema": {
            "type": "string",
            "example": "en-US",
        },
    },
    "Last-Modified": {
        "description": "The date and time of the most recent change to the server information. See https://developer.mozilla.org/en-US/docs/Web/",
        "schema": {
            "type": "string",
            "example": "Tue, 21 Feb 2023 07:28:00 GMT",
        },
    },
}


# https://iata-cargo.github.io/ONE-Record/stable/API-Security/server-information/#endpoint
@router.get(
    "/",
    tags=["server-information"],
    response_class=Response,
    responses={
        200: {
            "description": "The request to retrieve the ServerInformation has been successful",
            "headers": SERVER_INFORMATION_RESPONSE_HEADERS,
        },
        301: {
            "description": " Indicate that the server has moved permanently to a new location",
        },
        401: {
            "description": "Not authenticated or expired token",
        },
        403: {
            "description": "Not authorized to perform action",
        },
        404: {
            "description": "Resource Not Found",
        },
        405: {
            "description": "Method not allowed",
        },
        415: {
            "description": "Unsupported content type",
        },
        500: {
            "description": "Internal Server Error",
        },
    },
)
async def get_server_information(
    request: Request,
    accept: str = Header(
        alias="Accept",
        description=" 	The content type that you want the HTTP response to be formatted in.",
        openapi_examples={
            "application/ld+json": {"value": "application/ld+json"},
        },
    ),
):
    mime_type = get_mime_type_from_accept_header(accept)

    if mime_type not in SUPPORTED_MIMETYPES:
        error = Error(title="Unsupported content type")

        g = error.to_graph()
        serialized = g.serialize(format="application/ld+json")

        frame = {
            "@type": str(API.Error),
        }
        framed = pyld.jsonld.frame(orjson.loads(serialized), frame)

        context = {
            "@context": {
                "api": str(API._NS),
            }
        }
        compacted = pyld.jsonld.compact(framed, context)

        content = orjson.dumps(compacted)

        return Response(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            content=content,
            media_type="application/ld+json",
        )

    base_url = str(request.base_url)
    server_endpoint = AnyUrl(base_url)

    server_information = ServerInformation(
        has_data_holder=Organization(
            subject=URIRef(f"{base_url}/logistics-objects/_data-holder"),
            name="ACME Corporation",
        ),
        has_server_endpoint=server_endpoint,
        has_supported_api_version=[
            "2.2.0",
        ],
        has_supported_content_type=SUPPORTED_MIMETYPES,
        has_supported_language=[
            "en-US",
        ],
        has_supported_ontology=[
            URIRef(str(CARGO._NS)),
            URIRef(str(API._NS)),
        ],
    )

    g = server_information.to_graph()
    serialized = g.serialize(format=mime_type)

    if mime_type != "application/ld+json":
        return Response(
            headers={
                "Content-Type": mime_type,
                "Content-Language": "en-US",
            },
            content=serialized,
        )

    frame = {
        "@type": str(API.ServerInformation),
    }
    framed = pyld.jsonld.frame(orjson.loads(serialized), frame)

    context = {
        "api": str(API._NS),
        "cargo": str(CARGO._NS),
    }
    compacted = pyld.jsonld.compact(
        framed,
        context,
    )

    content = orjson.dumps(compacted)

    return Response(
        headers={
            "Content-Type": "application/ld+json",
            "Content-Language": "en-US",
        },
        content=content,
    )
