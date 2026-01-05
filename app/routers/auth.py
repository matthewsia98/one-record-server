import base64

import requests
from fastapi import APIRouter, Header
from pydantic import BaseModel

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

    decoded = base64.b64decode(encoded).decode("utf-8")
    client_id, client_secret = decoded.split(":", 1)
    # print(f"{client_id=}")
    # print(f"{client_secret=}")

    response = requests.post(
        "https://login.microsoftonline.com/2008ffa9-c9b2-4d97-9ad9-4ace25386be7/oauth2/v2.0/token",
        headers={"Authorization": auth_header},
        data={
            "grant_type": "client_credentials",
            # "scope": f"api://{client_id}/.default",
            "scope": "api://1623c5cc-6fcf-438e-b683-5c17e8508678/.default",
        },
    )

    response_json = response.json()

    return response_json
