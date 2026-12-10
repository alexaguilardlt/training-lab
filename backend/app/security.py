import secrets
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import settings

# auto_error=False: missing/malformed headers fall through to our own 401 below.
bearer_scheme = HTTPBearer(auto_error=False)


def require_sync_secret(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> None:
    expected = settings.sync_secret
    # Compare bytes: compare_digest only accepts ASCII str, and the token comes from the client.
    if (
        expected is None
        or credentials is None
        or not secrets.compare_digest(
            credentials.credentials.encode(), expected.encode()
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
