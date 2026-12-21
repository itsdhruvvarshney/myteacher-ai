import secrets
from html.parser import HTMLParser
from urllib.parse import urlsplit
from uuid import uuid4

import httpx
import pytest
from sqlalchemy import func, update

from app.identity.models import SessionRecord

API = "/api/v1"
START = API + "/auth/transactions"
SESSION = API + "/session"
PROFILE = API + "/me/profile"
PREFS = API + "/me/preferences"


class Form(HTMLParser):
    action = None
    register = None

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "form" and "action" in values:
            self.action = values["action"]
        if tag == "a" and "registration" in values.get("href", ""):
            self.register = values["href"]


def parse(page):
    form = Form()
    form.feed(page.text)
    return form


def credentials():
    return f"{uuid4()}@example.org", secrets.token_urlsafe(24)


def authorize(client, account, register=True, invalid=False, provider="http://identity:8080"):
    email, password = account
    payload = {"purpose": "sign_in_or_register"}
    if register:
        payload["adult_eligible"] = True
    start = client.post(START, json=payload)
    assert start.status_code == 200
    url = start.json()["data"]["authorization_url"]

    # The realm advertises browser URLs. Use its Compose address from the test container.
    def local(link):
        if link and link.startswith("/realms/"):
            return provider + link
        parts = urlsplit(link)
        assert parts.hostname == "localhost" and parts.scheme == "http"
        return provider + parts.path + "?" + parts.query

    with httpx.Client(timeout=20) as browser:
        form = parse(browser.get(local(url)))
        data = {"password": password}
        if register:
            form = parse(browser.get(local(form.register)))
            data.update(
                {"email": email, "firstName": "Test", "lastName": "Student", "password-confirm": password}
            )
        else:
            data["username"] = email
        result = browser.post(local(form.action), data=data)
        if invalid:
            assert result.status_code == 200 and parse(result).action
            assert client.get(SESSION).status_code == 401
            return
        assert result.status_code in (302, 303)
        callback = urlsplit(result.headers["location"])
        assert callback.path == API + "/auth/callback"
        path = callback.path + "?" + callback.query
        cookie = client.cookies.get("myteacher_login")
        callback_response = client.get(path)
        assert callback_response.status_code == 303
        session_cookie = next(
            c for c in callback_response.headers.get_list("set-cookie") if c.startswith("myteacher_session=")
        )
        assert all(
            attr in session_cookie for attr in ("HttpOnly", "SameSite=lax", "Path=/api/v1", "Max-Age=")
        )
        assert all(key not in callback_response.headers["location"] for key in ("token", "code=", "state="))
        assert client.get(path, headers={"Cookie": f"myteacher_login={cookie}"}).status_code == 401
    return client.get(SESSION).json()["data"]


def headers(session, etag):
    return {
        "Content-Type": "application/merge-patch+json",
        "Idempotency-Key": f'"{uuid4()}"',
        "If-Match": etag,
        "X-CSRF-Token": session["csrf_token"],
    }


def test_startup(client):
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/ready").status_code == 200
    assert SESSION in client.get("/openapi.json").json()["paths"]


@pytest.mark.parametrize("path", [SESSION, PROFILE, PREFS])
def test_protected(client, path):
    response = client.get(path)
    assert response.status_code == 401
    assert response.headers["cache-control"] == "no-store"
    assert response.json()["request_id"] == response.headers["x-request-id"]


def test_eligibility_origin(client):
    assert (
        client.post(START, json={"purpose": "sign_in_or_register", "adult_eligible": False}).status_code
        == 403
    )
    assert (
        client.post(
            START, json={"purpose": "sign_in_or_register"}, headers={"Origin": "https://example.org"}
        ).status_code
        == 403
    )


def test_register_login_logout(client):
    account = credentials()
    session = authorize(client, account)
    token = client.cookies.get("myteacher_session")
    assert client.post(SESSION + "/sign-out").status_code == 403
    assert (
        client.post(SESSION + "/sign-out", headers={"X-CSRF-Token": session["csrf_token"]}).status_code == 204
    )
    assert client.get(SESSION, headers={"Cookie": f"myteacher_session={token}"}).status_code == 401
    authorize(client, (account[0], secrets.token_hex(20)), False, True)
    assert authorize(client, account, False)["learner_id"] == session["learner_id"]


def test_profile_and_ownership(client):
    owner = authorize(client, credentials())
    original = client.get(PROFILE)
    edit = headers(owner, original.headers["etag"])
    data = {"field_of_study": "Physics"}
    saved = client.patch(PROFILE, headers=edit, json=data)
    assert saved.status_code == 200
    assert client.patch(PROFILE, headers=edit, json=data).headers["etag"] == saved.headers["etag"]
    assert client.patch(PROFILE, headers=edit, json={"education_level": "UG"}).status_code == 409
    assert (
        client.patch(PROFILE, headers=headers(owner, original.headers["etag"]), json=data).status_code == 412
    )
    other = authorize(client, credentials())
    assert other["learner_id"] != owner["learner_id"]
    assert client.get(PROFILE).json()["data"]["field_of_study"] is None
    assert client.patch(PROFILE, headers=headers(other, saved.headers["etag"]), json=data).status_code == 412
    assert client.patch(PROFILE, headers=edit, json=data).status_code == 403
    assert client.patch(PROFILE, headers=edit, json={"learner_id": owner["learner_id"]}).status_code == 422


def test_preferences(client):
    session = authorize(client, credentials())
    edit = headers(session, client.get(PREFS).headers["etag"])
    assert client.patch(PREFS, headers=edit, json={"language": "other"}).status_code == 422
    data = {"language": "hinglish", "interface_language": "hindi", "depth": "detailed"}
    assert client.patch(PREFS, headers=edit, json=data).status_code == 200
    result = client.get(PREFS).json()["data"]
    assert result.items() >= data.items() and result["revision"] == 2


def test_idle_expiry(client, app):
    session = authorize(client, credentials())
    with app.state.sessions.begin() as db:
        db.execute(
            update(SessionRecord)
            .where(SessionRecord.learner_id == session["learner_id"])
            .values(idle_expires_at=func.now())
        )
    assert client.get(SESSION).status_code == 401
