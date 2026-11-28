
import os
import secrets

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer


bearer_scheme = HTTPBearer(auto_error=False)


def require_reviewer(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> str:
    expected = os.getenv("REVIEWER_API_TOKEN", "")

    if not expected:
        raise HTTPException(
            status_code=503,
            detail="Reviewer authentication is not configured.",
        )

    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(
            status_code=401,
            detail="Reviewer authentication required.",
        )

    if not secrets.compare_digest(credentials.credentials, expected):
        raise HTTPException(
            status_code=403,
            detail="Reviewer is not authorized.",
        )

    return os.getenv("REVIEWER_ID", "demo-authorized-reviewer")
