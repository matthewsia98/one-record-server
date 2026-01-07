from typing import List, Optional

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.openapi.models import OAuthFlowClientCredentials
from fastapi.openapi.models import OAuthFlows as OAuthFlowsModel
from fastapi.security import OAuth2, SecurityScopes
from fastapi.security.utils import get_authorization_scheme_param
from jwt import PyJWKClient
from pydantic import BaseModel, TypeAdapter

from app.settings import settings


class DecodedJWT(BaseModel):
    aud: str
    iss: str
    iat: int
    nbf: int
    exp: int
    appid: str
    oid: str
    roles: List[str]
    sub: str


decoded_jwt_adapter = TypeAdapter(DecodedJWT)


class OAuth2ClientCredentials(OAuth2):
    def __init__(
        self,
        tokenUrl: str,
    ):
        flows = OAuthFlowsModel(
            clientCredentials=OAuthFlowClientCredentials(
                tokenUrl=tokenUrl,
            )
        )

        super().__init__(
            flows=flows,
        )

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


jwk_client = PyJWKClient(
    f"https://login.microsoftonline.com/{settings.azure_ad.tenant_id}/discovery/v2.0/keys"
)


oauth2_scheme = OAuth2ClientCredentials(
    tokenUrl="/token",
)


async def validate_and_decode_token(
    security_scopes: SecurityScopes,
    token: str = Depends(oauth2_scheme),
) -> DecodedJWT:
    """
    Validates a JWT issued by Azure AD using the JWKS keys.
    """
    signing_key = jwk_client.get_signing_key_from_jwt(token)

    decoded_token = jwt.decode(
        token,
        signing_key.key,
        algorithms=[signing_key.algorithm_name],
        audience=settings.azure_ad.application_id,
        issuer=f"https://sts.windows.net/{settings.azure_ad.tenant_id}/",
    )
    decoded_jwt = decoded_jwt_adapter.validate_python(decoded_token)

    required_scopes = set(security_scopes.scopes)
    jwt_scopes = set(decoded_jwt.roles)
    missing_scopes = required_scopes - jwt_scopes

    if missing_scopes:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Missing required scopes: {', '.join(missing_scopes)}",
        )

    return decoded_jwt
