from fastapi import Depends, HTTPException, status, Request
from slowapi import Limiter
from slowapi.util import get_remote_address

from .security import oauth2_scheme
from .auth import decode_access_token

# ------------------------------------
# RATE LIMITING
# ------------------------------------

def rate_limit_key(request: Request) -> str:
    """
    Use authenticated user for rate limiting.
    Fallback to IP if user is not available (e.g. login).
    """
    user = getattr(request.state, "user", None)
    if user:
        return f"user:{user}"
    return f"ip:{get_remote_address(request)}"

limiter = Limiter(key_func=rate_limit_key)

# ------------------------------------
# AUTH
# ------------------------------------

def get_current_user(
    request: Request,
    token: str = Depends(oauth2_scheme),
):
    payload = decode_access_token(token)

    if payload is None or "sub" not in payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="401 Unauthorized",
        )
    request.state.user = payload["sub"]
    return payload["sub"]
