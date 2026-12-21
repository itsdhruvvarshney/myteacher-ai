import hmac
from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Body, Header, Request, Response
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy import select

from app.errors import Problem, unauthorized
from app.identity.models import LoginTransaction
from app.identity.oidc import csrf_token, decrypt_context, digest, encrypt_context, random_token
from app.identity.schemas import (
    CurrentSession,
    LoginRequest,
    LoginStart,
    PreferencesPatch,
    PreferencesView,
    ProfilePatch,
    ProfileView,
    Result,
)
from app.identity.service import (
    authenticate,
    current_preferences,
    db_now,
    ensure_csrf,
    establish_session,
    get_profile,
    instant,
    pref_view,
    preferences_etag,
    profile_etag,
    update_preferences,
    update_profile,
)

router = APIRouter(
    prefix="/api/v1",
    tags=["Student identity"],
    responses={
        401: {"description": "Sign in again. Missing, revoked or expired session."},
        403: {"description": "Invalid origin, eligibility or CSRF proof."},
    },
)
SESSION_COOKIE = "myteacher_session"
LOGIN_COOKIE = "myteacher_login"


def success(request, data, etag=None):
    headers = {"ETag": etag} if etag else {}
    return JSONResponse({"data": data, "meta": {"request_id": request.state.request_id}}, headers=headers)


def settings(request):
    return request.app.state.settings


def require_origin(request):
    if request.headers.get("origin") != settings(request).frontend_origin:
        raise Problem(403, "action_forbidden", "This request origin is not permitted.")


def actor(request, db, mutation=False):
    config = settings(request)
    current = authenticate(db, config, request.cookies.get(SESSION_COOKIE))
    if mutation:
        require_origin(request)
        ensure_csrf(current, config, request.headers.get("x-csrf-token"))
    return current


def profile_media(request):
    if (
        request.headers.get("content-type", "").split(";")[0].strip().lower()
        != "application/merge-patch+json"
    ):
        raise Problem(415, "unsupported_media_type", "Use application/merge-patch+json.", "correct_input")


@router.post("/auth/transactions", response_model=Result[LoginStart])
def login_start(body: LoginRequest, request: Request):
    require_origin(request)
    config = settings(request)
    if body.adult_eligible is False:
        raise Problem(403, "action_forbidden", "This service is available to adult learners only.")
    state, nonce, verifier, browser = [random_token() for _ in range(4)]
    with request.app.state.sessions.begin() as db:
        expires = db_now(db) + timedelta(minutes=config.login_minutes)
        db.add(
            LoginTransaction(
                issuer=config.oidc_issuer,
                redirect_uri=config.oidc_redirect_uri,
                state_digest=digest(config, state),
                nonce_digest=digest(config, nonce),
                protected_pkce=encrypt_context(
                    config,
                    {"verifier": verifier, "adult": body.adult_eligible is True, "purpose": body.purpose},
                ),
                browser_binding_digest=digest(config, browser),
                expires_at=expires,
            )
        )
    response = success(
        request,
        {
            "authorization_url": request.app.state.oidc.authorization_url(state, nonce, verifier),
            "expires_at": instant(expires),
        },
    )
    response.set_cookie(
        LOGIN_COOKIE,
        browser,
        max_age=config.login_minutes * 60,
        httponly=True,
        secure=config.secure_cookies,
        samesite="lax",
        path="/api/v1/auth",
    )
    return response


@router.get("/auth/callback", status_code=303, response_class=RedirectResponse)
def login_callback(request: Request, state: str, code: str | None = None, error: str | None = None):
    config = settings(request)
    browser = request.cookies.get(LOGIN_COOKIE)
    if (
        not browser
        or len(browser) > 128
        or len(state) > 128
        or (code is None) == (error is None)
        or not (code or error)
        or (code and len(code) > 4096)
    ):
        raise unauthorized()
    for key in ("state", "code", "error", "iss"):
        if len(request.query_params.getlist(key)) > 1:
            raise unauthorized()
    if request.query_params.get("iss") not in (None, config.oidc_issuer):
        raise unauthorized()
    with request.app.state.sessions.begin() as db:
        tx = db.scalar(
            select(LoginTransaction)
            .where(LoginTransaction.state_digest == digest(config, state))
            .with_for_update()
        )
        if (
            not tx
            or tx.status != "pending"
            or tx.expires_at <= db_now(db)
            or (
                tx.issuer != config.oidc_issuer
                or tx.redirect_uri != config.oidc_redirect_uri
                or not hmac.compare_digest(tx.browser_binding_digest, digest(config, browser))
            )
        ):
            raise unauthorized()
        tx.status = "claimed"
        ident, nonce = tx.id, tx.nonce_digest
        context = decrypt_context(config, tx.protected_pkce)
        tx.protected_pkce = ""
    try:
        if error:
            raise unauthorized()
        issuer, subject = request.app.state.oidc.verify_code(code, context["verifier"], nonce)
        with request.app.state.sessions.begin() as db:
            token = establish_session(
                db,
                config,
                ident,
                issuer,
                subject,
                context["adult"],
                context["purpose"],
                request.cookies.get(SESSION_COOKIE),
            )
    except Exception:
        with request.app.state.sessions.begin() as db:
            tx = db.get(LoginTransaction, ident, with_for_update=True)
            if tx and tx.status == "claimed":
                tx.status = "failed"
        raise
    destination = "/onboarding" if context["adult"] else "/dashboard"
    response = RedirectResponse(config.frontend_origin + destination, status_code=303)
    response.delete_cookie(
        LOGIN_COOKIE, path="/api/v1/auth", secure=config.secure_cookies, httponly=True, samesite="lax"
    )
    response.set_cookie(
        SESSION_COOKIE,
        token,
        max_age=config.session_minutes * 60,
        secure=config.secure_cookies,
        httponly=True,
        samesite="lax",
        path="/api/v1",
    )
    return response


@router.get("/session", response_model=Result[CurrentSession])
def session_view(request: Request):
    with request.app.state.sessions.begin() as db:
        current = actor(request, db)
        return success(
            request,
            {
                "learner_id": str(current.learner.id),
                "eligible": True,
                "expires_at": instant(current.session.expires_at),
                "csrf_token": csrf_token(settings(request), current.cookie),
            },
        )


@router.post("/session/sign-out", status_code=204)
def sign_out(request: Request):
    with request.app.state.sessions.begin() as db:
        current = actor(request, db, mutation=True)
        current.session.revoked_at = db_now(db)
    result = Response(status_code=204)
    result.delete_cookie(
        SESSION_COOKIE, path="/api/v1", secure=settings(request).secure_cookies, httponly=True, samesite="lax"
    )
    return result


@router.get("/me/profile", response_model=Result[ProfileView])
def profile(request: Request):
    with request.app.state.sessions.begin() as db:
        current = actor(request, db)
        return success(request, get_profile(current.learner), profile_etag(current.learner))


@router.patch("/me/profile", response_model=Result[ProfileView])
def patch_profile(
    request: Request,
    body: Annotated[ProfilePatch, Body(media_type="application/merge-patch+json")],
    idempotency_key: str | None = Header(default=None),
    if_match: str | None = Header(default=None),
):
    profile_media(request)
    with request.app.state.sessions.begin() as db:
        current = actor(request, db, mutation=True)
        data, etag = update_profile(
            db,
            settings(request),
            current.learner,
            body.model_dump(exclude_unset=True),
            idempotency_key,
            if_match,
        )
        return success(request, data, etag)


@router.get("/me/preferences", response_model=Result[PreferencesView])
def preferences(request: Request):
    with request.app.state.sessions.begin() as db:
        current = actor(request, db)
        pref = current_preferences(db, current.learner)
        return success(request, pref_view(pref), preferences_etag(pref))


@router.patch("/me/preferences", response_model=Result[PreferencesView])
def patch_preferences(
    request: Request,
    body: Annotated[PreferencesPatch, Body(media_type="application/merge-patch+json")],
    idempotency_key: str | None = Header(default=None),
    if_match: str | None = Header(default=None),
):
    profile_media(request)
    with request.app.state.sessions.begin() as db:
        current = actor(request, db, mutation=True)
        data, etag = update_preferences(
            db,
            settings(request),
            current.learner,
            body.model_dump(exclude_unset=True),
            idempotency_key,
            if_match,
        )
        return success(request, data, etag)
