import os

from fastapi import Depends, HTTPException, status
from fastapi.security import APIKeyHeader


api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_api_key(api_key=Depends(api_key_header)):
    """Validate the request API key.

    Args:
        api_key: Required. Value received in the `X-API-Key` header.

    Returns:
        The validated API key.

    Raises:
        HTTPException: Raised when the key is missing or invalid.
    """
    expected_key = os.getenv("API_KEY")
    if not expected_key:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="API_KEY environment variable is not configured.",
        )

    if not api_key or api_key != expected_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key.",
        )
    return api_key
