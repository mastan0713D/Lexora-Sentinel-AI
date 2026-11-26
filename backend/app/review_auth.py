"""
Minimal reviewer authentication dependency for the demo.

Set REVIEWER_API_TOKEN in the environment. For production, replace this
single shared token with your organization's SSO/OIDC and role-based access.
"""
import os
import secrets
from fastapi import Header, HTTPException


def require_reviewer(authorization: str | None = Header(default=None)) -> str:
    expected = os.getenv("REVIEWER_API_TOKEN", "")
    if not expected:
        raise HTTPException(
            status_code=503,
            detail="Reviewer authentication is not configured.",
        )

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Reviewer authentication required.")

    supplied = authorization.removeprefix("Bearer ").strip()
    if not secrets.compare_digest(supplied, expected):
        raise HTTPException(status_code=403, detail="Reviewer is not authorized.")

    # Demo identity only. Production identity must come from verified SSO claims.
    return os.getenv("REVIEWER_ID", "demo-authorized-reviewer")
