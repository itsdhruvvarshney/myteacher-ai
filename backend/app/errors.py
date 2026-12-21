from uuid import uuid4

from fastapi import Request
from fastapi.responses import JSONResponse, RedirectResponse


class Problem(Exception):
    def __init__(self, status: int, code: str, detail: str, action: str = "none", retryable: bool = False):
        self.status, self.code, self.detail = status, code, detail
        self.action, self.retryable = action, retryable


def problem_response(request: Request, problem: Problem):
    if request.url.path == "/api/v1/auth/callback" and "text/html" in request.headers.get("accept", ""):
        return RedirectResponse(request.app.state.settings.frontend_origin + "/login?failed", status_code=303)
    headers = {"WWW-Authenticate": 'Session realm="myteacher"'} if problem.status == 401 else {}
    return JSONResponse(
        status_code=problem.status,
        media_type="application/problem+json",
        headers=headers,
        content={
            "type": f"urn:myteacher:error:{problem.code}",
            "title": problem.code.replace("_", " ").capitalize(),
            "status": problem.status,
            "code": problem.code,
            "detail": problem.detail,
            "request_id": getattr(request.state, "request_id", str(uuid4())),
            "retryable": problem.retryable,
            "recovery_action": problem.action,
        },
    )


def unauthorized():
    return Problem(401, "authentication_required", "Please sign in to continue.", "sign_in")
