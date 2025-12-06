import os
import json
import asyncio
from typing import Optional, Any
from redis import asyncio as aioredis # Async Redis client
from morph_api.utils.logger import app_logger

class CacheManager:
    def __init__(self):
        self.redis = None
        self.memory_cache = {} # Fallback for local dev
        self.use_redis = False

    async def init(self, redis_url: str = None):
        """Initialize connection pool"""
        if redis_url:
            app_logger.info(f"⚡ Initializing Redis Cache: {redis_url}")
            self.redis = aioredis.from_url(redis_url, decode_responses=True)
            self.use_redis = True
        else:
            app_logger.warning("⚠️ No Redis URL found. Using In-Memory Cache (Not for production).")

    async def close(self):
        if self.redis:
            await self.redis.close()

    def _generate_key(self, endpoint_name: str, params: dict) -> str:
        """
        Creates a unique key based on inputs.
        Example: "cache:get_books:page=1&limit=10"
        """
        # Sort params to ensure ?a=1&b=2 generates same key as ?b=2&a=1
        sorted_params = sorted(params.items())
        param_str = "&".join([f"{k}={v}" for k, v in sorted_params])
        return f"cache:{endpoint_name}:{param_str}"

    async def get(self, endpoint_name: str, params: dict) -> Optional[Any]:
        key = self._generate_key(endpoint_name, params)
        
        if self.use_redis:
            data = await self.redis.get(key)
            return json.loads(data) if data else None
        else:
            return self.memory_cache.get(key)

    async def set(self, endpoint_name: str, params: dict, data: Any, ttl_seconds: int):
        key = self._generate_key(endpoint_name, params)
        
        # Serialize data to JSON string
        json_data = json.dumps(data, default=str) # default=str handles Dates/Decimals

        if self.use_redis:
            await self.redis.set(key, json_data, ex=ttl_seconds)
        else:
            self.memory_cache[key] = data
            # Note: Implementing TTL in simple dict is complex, 
            # usually we just ignore TTL for local dev memory cache.

# Singleton
cache_manager = CacheManager()