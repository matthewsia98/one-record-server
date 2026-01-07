import base64
from typing import List

import aiohttp
from fastapi import APIRouter, Form, Header, HTTPException, status
from pydantic import BaseModel

from app.settings import settings

router = APIRouter()


class TokenResponse(BaseModel):
    token_type: str
    expires_in: int
    ext_expires_in: int
    access_token: str


class TokenErrorDetails(BaseModel):
    error: str
    error_description: str
    error_codes: List[int]
    timestamp: str
    trace_id: str
    correlation_id: str
    error_uri: str


class TokenErrorResponse(BaseModel):
    detail: TokenErrorDetails


@router.post(
    "/token",
    response_model=TokenResponse,
    responses={
        status.HTTP_400_BAD_REQUEST: {
            "model": TokenErrorResponse,
        },
        status.HTTP_401_UNAUTHORIZED: {
            "model": TokenErrorResponse,
        },
    },
)
async def login_for_access_token(
    authorization: str = Header(default=""),
    grant_type: str = Form(..., regex="client_credentials"),
    client_id: str = Form(default=""),
    client_secret: str = Form(default=""),
):
    if authorization is not None:
        scheme, encoded = authorization.split(" ", 1)
        if scheme.lower() == "basic":
            decoded = base64.b64decode(encoded).decode("utf-8")
            client_id, client_secret = decoded.split(":", 1)

    if not client_id or not client_secret:
        raise HTTPException(
            status_code=400,
            detail="client_id and client_secret are required",
        )

    async with aiohttp.ClientSession() as session:
        async with session.post(
            f"https://login.microsoftonline.com/{settings.azure_ad.tenant_id}/oauth2/v2.0/token",
            data={
                "grant_type": grant_type,
                "scope": f"{settings.azure_ad.application_id}/.default",
                "client_id": client_id,
                "client_secret": client_secret,
            },
        ) as response:
            response_json = await response.json()

            if response.ok:
                return response_json
            else:
                raise HTTPException(
                    status_code=response.status,
                    detail=response_json,
                )
