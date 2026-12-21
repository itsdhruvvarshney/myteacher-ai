import base64
import hashlib
import time
from types import SimpleNamespace
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from pydantic import ValidationError
from sqlalchemy import select, text, update
from test_identity import API, PREFS, PROFILE, SESSION, START, authorize, credentials, headers

from app.config import Settings
from app.errors import Problem
from app.identity.models import Binding, LoginTransaction
from app.identity.oidc import decrypt_context, digest
from app.identity.service import set_owner

CALLBACK = API + "/auth/callback"


def test_callback_binding(client, app, caplog):
    config = app.state.settings
    response = client.post(START, json={"purpose": "sign_in_or_register"})
    cookie = response.headers["set-cookie"]
    assert all(attr in cookie for attr in ("HttpOnly", "SameSite=lax", "Path=/api/v1/auth", "Max-Age="))
    params = parse_qs(urlsplit(response.json()["data"]["authorization_url"]).query)
    state = params["state"][0]
    assert params["redirect_uri"] == [config.oidc_redirect_uri]
    assert params["code_challenge_method"] == ["S256"]
    with app.state.sessions() as db:
        tx = db.scalar(select(LoginTransaction).where(LoginTransaction.state_digest == digest(config, state)))
        verifier = decrypt_context(config, tx.protected_pkce)["verifier"]
        expected = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
        assert params["code_challenge"] == [expected]
        assert tx.nonce_digest == digest(config, params["nonce"][0])
    for url in [
        "state=wrong&error=cancel",
        f"state={state}&code=a&error=",
        f"state={state}&state=x&code=a",
        f"state={state}&iss=wrong&code=a",
    ]:
        assert client.get(CALLBACK + "?" + url).status_code == 401
    path = CALLBACK + "?state=" + state + "&error=access_denied"
    assert client.get(path, headers={"cookie": "myteacher_login=wrong"}).status_code == 401
    error = client.get(path, headers={"Accept": "text/html"})
    assert error.status_code == 303 and error.headers["location"] == config.frontend_origin + "/login?failed"
    assert client.get(SESSION).status_code == 401
    assert client.get(path).status_code == 401
    for record in caplog.records:
        if record.name == "uvicorn.error":
            assert all(value not in record.message for value in (state, verifier, params["nonce"][0]))


def test_cors(client, app):
    for origin, status in [(app.state.settings.frontend_origin, 200), ("https://other.example", 400)]:
        r = client.options(
            PROFILE,
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "PATCH",
                "Access-Control-Request-Headers": "x-csrf-token,if-match,idempotency-key",
            },
        )
        assert r.status_code == status
        assert r.headers.get("access-control-allow-origin") == (origin if status == 200 else None)


def test_production_guards():
    with pytest.raises(ValidationError):
        Settings(environment="production")
    with pytest.raises(ValidationError):
        Settings(oidc_redirect_uri="http://localhost:8000/unregistered")
    with pytest.raises(ValidationError):
        Settings(oidc_issuer="https://issuer.example/#fragment")


def test_token_validation(app, monkeypatch):
    # Isolate claim checks with short-lived test keys. The integration suite uses real Keycloak keys.
    config = app.state.settings
    provider = app.state.oidc
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    other = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    monkeypatch.setattr(
        provider.keys, "get_signing_key_from_jwt", lambda token: SimpleNamespace(key=key.public_key())
    )
    now = int(time.time())
    claims = dict(
        iss=config.oidc_issuer, aud=config.oidc_client_id, sub="student", exp=now + 60, iat=now, nonce="one"
    )

    def verify(**changes):
        signing_key = changes.pop("key", key)
        token = jwt.encode({**claims, **changes}, signing_key, algorithm="RS256")
        monkeypatch.setattr(httpx, "post", lambda *a, **k: httpx.Response(200, json={"id_token": token}))
        return provider.verify_code("code", "proof", digest(config, "one"))

    assert verify() == (config.oidc_issuer, "student")
    for change in [
        dict(iss="other"),
        dict(aud="other"),
        dict(nonce="two"),
        dict(key=other),
        dict(exp=now - 1),
        dict(azp="other"),
        dict(iat=now + 600),
    ]:
        with pytest.raises(Problem) as error:
            verify(**change)
        assert error.value.status == 401


def test_two_students(client, app):
    first = credentials()
    owner = authorize(client, first)
    own = client.get(PREFS)
    assert (
        client.patch(
            PREFS, headers=headers(owner, own.headers["etag"]), json={"language": "hindi"}
        ).status_code
        == 200
    )
    other = authorize(client, credentials())
    assert client.get(PREFS, params={"learner_id": owner["learner_id"]}).json()["data"]["language"] is None
    edit = headers(other, client.get(PREFS).headers["etag"])
    assert (
        client.patch(
            PREFS, headers=edit, json={"learner_id": owner["learner_id"], "language": "english"}
        ).status_code
        == 422
    )
    assert client.patch(PREFS, headers=edit, json={"language": "english"}).status_code == 200
    assert authorize(client, first, False)["learner_id"] == owner["learner_id"]
    assert client.get(PREFS).json()["data"]["language"] == "hindi"
    with app.state.sessions.begin() as db:
        db.execute(
            update(Binding)
            .where(Binding.learner_id == owner["learner_id"])
            .values(binding_state="revoked", retired_at=text("now()"))
        )
    assert client.get(PROFILE).status_code == 401


def test_transaction_local_policy(app):
    with app.state.sessions() as db:
        with db.begin():
            owner = uuid4()
            db.execute(
                text(
                    "INSERT INTO identity.access_fences (id,scope_kind,scope_learner_id,scope_key,scope_type,target_ref,epoch,denied,coverage_state) VALUES (:id,'learner',:id,:id,'learner',:id,0,false,'verified')"
                ),
                {"id": owner},
            )
            db.execute(
                text(
                    "INSERT INTO identity.learners (id,fence_key,access_state,adult_declared,profile_revision,created_at,updated_at) VALUES (:id,:id,'active',true,1,now(),now())"
                ),
                {"id": owner},
            )
            db.execute(text("SET LOCAL ROLE teacher_api"))
            assert not db.scalar(text("SELECT count(*) FROM identity.learners"))
            set_owner(db, owner)
            assert db.scalars(text("SELECT id FROM identity.learners")).all() == [owner]
            set_owner(db, uuid4())
            assert not db.scalar(text("SELECT count(*) FROM identity.learners"))
        with db.begin():
            db.execute(text("SET LOCAL ROLE teacher_api"))
            assert not db.scalar(text("SELECT count(*) FROM identity.learners"))
            assert not db.scalar(text("SELECT count(*) FROM identity.preferences"))
