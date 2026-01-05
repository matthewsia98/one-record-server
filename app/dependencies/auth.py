from typing import Optional

import jwt
import requests
from fastapi import Depends, HTTPException, Request, status
from fastapi.openapi.models import OAuthFlowClientCredentials
from fastapi.openapi.models import OAuthFlows as OAuthFlowsModel
from fastapi.security import OAuth2
from fastapi.security.utils import get_authorization_scheme_param
from jwt.algorithms import RSAAlgorithm


class OAuth2ClientCredentials(OAuth2):
    def __init__(
        self,
        tokenUrl: str,
        scheme_name: Optional[str] = None,
        scopes: Optional[dict] = None,
        auto_error: bool = True,
    ):
        if not scopes:
            scopes = {}

        flows = OAuthFlowsModel(
            clientCredentials=OAuthFlowClientCredentials(
                tokenUrl=tokenUrl, scopes=scopes
            )
        )

        super().__init__(flows=flows, scheme_name=scheme_name, auto_error=auto_error)

    async def __call__(self, request: Request) -> Optional[str]:
        authorization = request.headers.get("Authorization")
        scheme, token = get_authorization_scheme_param(authorization)

        if not authorization or scheme.lower() != "bearer":
            if self.auto_error:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Not authenticated",
                    headers={"WWW-Authenticate": "Bearer"},
                )
            else:
                return None

        return token


oauth2_scheme = OAuth2ClientCredentials(
    tokenUrl="/token",
)


async def validate_and_decode_token(
    access_token: str = Depends(oauth2_scheme),
) -> Optional[dict]:
    """
    Validates a JWT issued by Azure AD using the JWKS keys.
    """
    tenant_id = "2008ffa9-c9b2-4d97-9ad9-4ace25386be7"  # Use your actual tenant ID
    # app_id = "3c594127-2170-4adc-90d6-dfa81192a8ae"

    # try:
    # 1. Fetch public keys from Azure AD
    jwks_url = f"https://login.microsoftonline.com/{tenant_id}/discovery/v2.0/keys"
    response = requests.get(jwks_url)
    response.raise_for_status()
    keys = response.json().get("keys", [])

    # 2. Extract header from JWT to get the 'kid'
    unverified_header = jwt.get_unverified_header(access_token)
    if not unverified_header:
        raise Exception("JWT header not found")
    kid = unverified_header.get("kid")
    if not kid:
        raise Exception("JWT kid not found")

    # 3. Find the matching public key
    public_key = None
    for key in keys:
        if key["kid"] == kid:
            public_key = RSAAlgorithm.from_jwk(key)
            break
    if not public_key:
        raise Exception("Public key not found for this kid")

    print(access_token)
    # 4. Decode and verify the JWT
    decoded_token = jwt.decode(
        access_token,
        public_key,
        algorithms=[unverified_header.get("alg", "RS256")],
        audience="api://1623c5cc-6fcf-438e-b683-5c17e8508678",
        issuer=f"https://sts.windows.net/{tenant_id}/",
    )

    # Optional: check scopes (if you want)
    # if "scp" not in decoded_token or "api://<app_id>/.default" not in decoded_token["scp"].split():
    #     raise Exception("Required scope not found")

    return decoded_token

    # except jwt.ExpiredSignatureError:
    #     print("The token has expired.")
    #     return None
    # except jwt.InvalidTokenError as e:
    #     print(f"Invalid token: {e}")
    #     return None
    # except Exception as e:
    #     print(f"Token validation error: {e}")
    #     return None
