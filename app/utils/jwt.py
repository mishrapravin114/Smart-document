from typing import Optional
from fastapi import HTTPException, Security
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import jwt
from pydantic import ValidationError
import os

security = HTTPBearer()

def verify_jwt_token(credentials: HTTPAuthorizationCredentials = Security(security)) -> dict:
    """
    Verify JWT token from gopark-backend
    """
    try:
        jwt_public_key = os.getenv("JWT_PUBLIC_KEY", "")
        payload = jwt.decode(
            credentials.credentials,
            jwt_public_key,
            algorithms=["HS256"]
        )
        return payload
    except (jwt.JWTError, ValidationError) as e:
        print(e)
        raise HTTPException(
            status_code=403,
            detail="Could not validate credentials",
        )
