from typing import List, Optional, Dict, Any, Union
from pydantic import BaseModel, Field, validator

class CacheConfig(BaseModel):
    enabled: bool = False
    ttl: int = 60

class EndpointConfig(BaseModel):
    name: str
    path: str
    method: str
    description: Optional[str] = None
    auth: bool = False
    action: str
    payload: str
    cache: Optional[CacheConfig] = None
    body_schema: Optional[Dict[str, str]] = None
    
    @validator("method")
    def validate_method(cls, v):
        allowed = ["GET", "POST", "PUT", "DELETE", "PATCH"]
        if v.upper() not in allowed:
            raise ValueError(f"Method must be one of {allowed}")
        return v.upper()

class SecurityConfig(BaseModel):
    secret_key: Optional[str] = None
    algorithm: str = "HS256"

class GlobalConfig(BaseModel):
    database_url: Optional[str] = None
    redis_url: Optional[str] = None
    security: Optional[SecurityConfig] = None
    endpoints: List[EndpointConfig] = []
