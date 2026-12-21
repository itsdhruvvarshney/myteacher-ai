import base64
import hashlib
import hmac
import json
import secrets
from urllib.parse import urlencode

import httpx
import jwt
from cryptography.fernet import Fernet
from jwt import PyJWKClient

from app.config import Settings
from app.errors import Problem, unauthorized


def random_token():
    return secrets.token_urlsafe(32)


def digest(settings: Settings, value: str):
    return hmac.new(
        settings.app_secret.get_secret_value().encode(), value.encode(), hashlib.sha256
    ).hexdigest()


def csrf_token(settings: Settings, session_token: str):
    return digest(settings, "csrf:" + session_token)


def encrypt_context(settings: Settings, context: dict):
    key = base64.urlsafe_b64encode(bytes.fromhex(digest(settings, "pkce-encryption")))
    return Fernet(key).encrypt(json.dumps(context).encode()).decode()


def decrypt_context(settings: Settings, ciphertext: str):
    key = base64.urlsafe_b64encode(bytes.fromhex(digest(settings, "pkce-encryption")))
    return json.loads(Fernet(key).decrypt(ciphertext.encode()))


class OidcProvider:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.keys = PyJWKClient(settings.oidc_jwks_uri, timeout=5)

    def authorization_url(self, state, nonce, verifier):
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
        params = dict(
            client_id=self.settings.oidc_client_id,
            redirect_uri=self.settings.oidc_redirect_uri,
            response_type="code",
            scope="openid",
            state=state,
            nonce=nonce,
            prompt="login",
            code_challenge=challenge,
            code_challenge_method="S256",
        )
        return self.settings.oidc_authorization_endpoint + "?" + urlencode(params)

    def verify_code(self, code, verifier, expected_nonce_digest):
        config = self.settings
        form = dict(
            grant_type="authorization_code",
            code=code,
            redirect_uri=config.oidc_redirect_uri,
            client_id=config.oidc_client_id,
            code_verifier=verifier,
        )
        auth = None
        if config.oidc_client_secret:
            auth = (config.oidc_client_id, config.oidc_client_secret.get_secret_value())
        try:
            response = httpx.post(
                config.oidc_token_endpoint, data=form, auth=auth, timeout=10, follow_redirects=False
            )
            if response.status_code >= 500:
                raise Problem(
                    503, "outcome_unconfirmed", "Sign-in could not be confirmed. Try again.", "sign_in"
                )
            if response.status_code != 200:
                raise unauthorized()
            token = response.json()["id_token"]
            key = self.keys.get_signing_key_from_jwt(token)
            claims = jwt.decode(
                token,
                key.key,
                algorithms=["RS256"],
                issuer=config.oidc_issuer,
                audience=config.oidc_client_id,
                leeway=0,
                options={"require": ["iss", "sub", "aud", "exp", "iat", "nonce"]},
            )
        except httpx.RequestError:
            raise Problem(503, "outcome_unconfirmed", "Sign-in could not be confirmed. Try again.", "sign_in")
        except (jwt.PyJWTError, KeyError, ValueError, TypeError):
            raise unauthorized()
        if not isinstance(claims["nonce"], str) or not hmac.compare_digest(
            digest(config, claims["nonce"]), expected_nonce_digest
        ):
            raise unauthorized()
        subject = claims["sub"]
        if not isinstance(subject, str) or not subject.strip() or "\x00" in subject or len(subject) > 255:
            raise unauthorized()
        if (
            isinstance(claims["aud"], list)
            and len(claims["aud"]) > 1
            and claims.get("azp") != config.oidc_client_id
        ):
            raise unauthorized()
        if "azp" in claims and claims["azp"] != config.oidc_client_id:
            raise unauthorized()
        return claims["iss"], subject
