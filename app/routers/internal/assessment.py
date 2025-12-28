from __future__ import annotations

import aiohttp
import orjson
import pyld
from devtools import debug
from fastapi import APIRouter, Depends, Response, status

from app.dependencies.http_client import get_http_client
from app.models.internal.assessment import Assessment
from app.namespaces import API, CARGO

router = APIRouter()


@router.post(
    "/internal/assessment",
    tags=["internal"],
    # status_code=status.HTTP_201_CREATED,
    # response_class=Response,
)
async def create_assessment(
    assessment: Assessment,
    http_client: aiohttp.ClientSession = Depends(get_http_client),
):
    debug(assessment)

    if len(assessment.errors) > 0:
        g = assessment.to_verification_graph()

        serialized = g.serialize(format="json-ld")
        FRAME = {
            "@context": {
                "api": str(API._NS),
            },
            "@type": str(API.Verification),
            "@embed": "@always",
        }
        framed = pyld.jsonld.frame(orjson.loads(serialized), FRAME)
        compacted = pyld.jsonld.compact(framed, FRAME)

        return Response(
            status_code=status.HTTP_201_CREATED,
            content=orjson.dumps(compacted),
            media_type="application/ld+json",
        )
    else:
        g = assessment.to_logistics_event_graph()
        serialized = g.serialize(format="json-ld")
        # debug(serialized)
        FRAME = {
            "@context": {
                "cargo": str(CARGO._NS),
            },
            "@type": str(CARGO.LogisticsEvent),
            "@embed": "@always",
        }
        framed = pyld.jsonld.frame(orjson.loads(serialized), FRAME)
        # debug(framed)
        compacted = pyld.jsonld.compact(framed, FRAME)

        # debug(compacted)

        try:
            url = "/".join(
                [
                    str(assessment.target).rstrip("/"),
                    "logistics-events",
                ]
            )
            debug(url)
            async with http_client.post(
                url,
                json=compacted,
                headers={
                    "Accept": "application/ld+json",
                    "Content-Type": "application/ld+json",
                },
            ) as response:
                debug(response.status)
        except Exception as e:
            debug(e)

        return Response(
            status_code=status.HTTP_201_CREATED,
            content=orjson.dumps(compacted),
            media_type="application/ld+json",
        )
