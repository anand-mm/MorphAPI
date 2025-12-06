from fastapi import HTTPException, Security, status, Request
from fastapi.security import APIKeyHeader, OAuth2PasswordBearer
from jose import jwt, JWTError
from typing import Optional

# This makes the "Lock" icon appear in Swagger UI
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token", auto_error=False)

class SecurityManager:
    def __init__(self, config: dict):
        self.enabled = config.get("enabled", False)
        self.secret_key = config.get("secret_key", "default_secret")
        self.algorithm = config.get("algorithm", "HS256")
        self.default_policy = config.get("default_policy", "allow_all")
        self.public_paths = config.get("public_paths", [])

    def is_protected(self, path: str, explicit_auth_flag: Optional[bool]) -> bool:
        """
        Decides if an endpoint needs security based on:
        1. Explicit YAML flag (highest priority)
        2. Public Paths list (wildcard matching)
        3. Default Policy (lowest priority)
        """
        # 1. Explicit Override
        if explicit_auth_flag is not None:
            return explicit_auth_flag

        if not self.enabled:
            return False

        # 2. Check Public Paths (Prefix matching)
        # e.g. if path is "/public/news" and whitelist has "/public/"
        for public_path in self.public_paths:
            clean_check = public_path.replace("*", "")
            if path.startswith(clean_check):
                return False

        # 3. Default Policy
        return self.default_policy == "deny_all"

    async def verify_token(self, token: str = Security(oauth2_scheme)):
        """
        The Dependency injected into protected routes.
        """
        if not self.enabled:
            return None

        if not token:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
                headers={"WWW-Authenticate": "Bearer"},
            )

        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            # You can extract user_id or roles here: payload.get("sub")
            return payload
        except JWTError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )

# We will initialize this in the engine using the loaded config