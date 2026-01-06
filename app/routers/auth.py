import aiohttp
from fastapi import APIRouter, Header
from pydantic import BaseModel

from app.settings import settings

router = APIRouter()


class TokenResponse(BaseModel):
    token_type: str
    expires_in: int
    ext_expires_in: int
    access_token: str


@router.post("/token", response_model=TokenResponse)
async def login_for_access_token(
    auth_header: str = Header(alias="Authorization"),
):
    scheme, encoded = auth_header.split(" ", 1)

    if scheme.lower() != "basic":
        raise ValueError("Not Basic auth")

    # decoded = base64.b64decode(encoded).decode("utf-8")
    # client_id, client_secret = decoded.split(":", 1)
    # print(f"{client_id=}")
    # print(f"{client_secret=}")

    async with aiohttp.ClientSession() as session:
        async with session.post(
            f"https://login.microsoftonline.com/{settings.azure_ad.tenant_id}/oauth2/v2.0/token",
            headers={
                "Authorization": auth_header,
            },
            data={
                "grant_type": "client_credentials",
                "scope": f"{settings.azure_ad.application_id}/.default",
            },
        ) as response:
            response.raise_for_status()
            response_json = await response.json()

            return response_json
