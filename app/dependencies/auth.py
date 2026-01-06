import time
from typing import Optional, Set, cast

import aiohttp
import jwt
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey
from fastapi import Depends, HTTPException, Request, status
from fastapi.openapi.models import OAuthFlowClientCredentials
from fastapi.openapi.models import OAuthFlows as OAuthFlowsModel
from fastapi.security import OAuth2
from fastapi.security.utils import get_authorization_scheme_param
from jwt.algorithms import RSAAlgorithm

from app.settings import settings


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


class JWKSProvider:
    def __init__(self, jwks_url: str):
        self.jwks_url = jwks_url
        self.last_fetch = 0
        self.keys: dict[str, RSAPublicKey] = dict()

    async def refresh(self):
        async with aiohttp.ClientSession() as session:
            async with session.get(self.jwks_url) as response:
                response.raise_for_status()
                response_json = await response.json()

                jwks = response_json.get("keys", [])
                self.keys = {
                    key["kid"]: cast(RSAPublicKey, RSAAlgorithm.from_jwk(key))
                    for key in jwks
                }

                self.last_fetch = time.monotonic()

    async def get_key(self, kid: str) -> RSAPublicKey:
        if not self.keys or (time.monotonic() - self.last_fetch) > 3600:
            await self.refresh()

        key = self.keys.get(kid)
        if not key:
            await self.refresh()
            key = self.keys.get(kid)

        if not key:
            raise Exception("Public key not found for this kid")

        return key


oauth2_scheme = OAuth2ClientCredentials(
    tokenUrl="/token",
)
jwks_provider = JWKSProvider(
    f"https://login.microsoftonline.com/{settings.azure_ad.tenant_id}/discovery/v2.0/keys",
)


async def validate_and_decode_token(
    access_token: str = Depends(oauth2_scheme),
) -> dict:
    """
    Validates a JWT issued by Azure AD using the JWKS keys.
    """
    try:
        unverified_header = jwt.get_unverified_header(access_token)
        if not unverified_header:
            raise Exception("JWT header not found")
        kid = unverified_header.get("kid")
        if not kid:
            raise Exception("JWT kid not found")

        public_key = await jwks_provider.get_key(kid)

        decoded_token = jwt.decode(
            access_token,
            public_key,
            algorithms=[unverified_header.get("alg", "RS256")],
            audience=settings.azure_ad.application_id,
            issuer=f"https://sts.windows.net/{settings.azure_ad.tenant_id}/",
        )

        return decoded_token
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except jwt.InvalidTokenError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid token: {e}",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token validation error: {e}",
            headers={"WWW-Authenticate": "Bearer"},
        )


def verify_roles(required_roles: Set[str]):
    async def _verify_roles(
        decoded_token: dict = Depends(validate_and_decode_token),
    ):
        token_roles = set(decoded_token.get("roles", []))
        missing_roles = required_roles - token_roles

        if missing_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing required roles: {', '.join(missing_roles)}",
            )

    return _verify_roles
