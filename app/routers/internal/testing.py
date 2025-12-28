from fastapi import APIRouter, Depends, Header, Response
from rdflib import Graph

from app.dependencies.graph import parse_graph
from app.namespaces import API, CARGO
from app.utils.rdf import get_mime_type_from_accept_header

router = APIRouter()


@router.post("/internal/echo", tags=["internal"])
async def echo(accept: str = Header(...), g: Graph = Depends(parse_graph)):
    mime_type = get_mime_type_from_accept_header(accept)

    return Response(
        content=g.serialize(
            format=mime_type,
            context={
                "cargo": CARGO._NS,
                "api": API._NS,
            },
        ),
        media_type=mime_type,
    )
