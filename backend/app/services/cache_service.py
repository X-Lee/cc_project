import json
from typing import Optional, Union
from app.config import settings


class MemoryCache:
    def __init__(self):
        self._store: dict[str, str] = {}

    async def get(self, key: str) -> Optional[str]:
        return self._store.get(key)

    async def set(self, key: str, value: str, ttl: int = 300):
        self._store[key] = value

    async def delete(self, key: str):
        self._store.pop(key, None)

    async def clear_pattern(self, pattern: str):
        prefix = pattern.replace("*", "")
        keys_to_delete = [k for k in self._store if k.startswith(prefix)]
        for k in keys_to_delete:
            del self._store[k]


class RedisCache:
    def __init__(self):
        self._redis = None

    async def connect(self):
        import redis.asyncio as aioredis
        self._redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)

    async def disconnect(self):
        if self._redis:
            await self._redis.close()

    async def get(self, key: str) -> Optional[str]:
        if not self._redis:
            return None
        return await self._redis.get(key)

    async def set(self, key: str, value: str, ttl: int = 300):
        if self._redis:
            await self._redis.set(key, value, ex=ttl)

    async def delete(self, key: str):
        if self._redis:
            await self._redis.delete(key)

    async def clear_pattern(self, pattern: str):
        if self._redis:
            async for key in self._redis.scan_iter(match=pattern):
                await self._redis.delete(key)


class CacheService:
    def __init__(self):
        self._backend: Union[MemoryCache, RedisCache] = MemoryCache()

    async def connect(self):
        if settings.USE_REDIS:
            try:
                redis_cache = RedisCache()
                await redis_cache.connect()
                self._backend = redis_cache
            except Exception:
                self._backend = MemoryCache()
        else:
            self._backend = MemoryCache()

    async def disconnect(self):
        if isinstance(self._backend, RedisCache):
            await self._backend.disconnect()

    async def get(self, key: str) -> Optional[str]:
        return await self._backend.get(key)

    async def get_json(self, key: str):
        val = await self.get(key)
        return json.loads(val) if val else None

    async def set(self, key: str, value: str, ttl: int = 300):
        await self._backend.set(key, value, ttl)

    async def set_json(self, key: str, value, ttl: int = 300):
        await self.set(key, json.dumps(value, default=str), ttl)

    async def delete(self, key: str):
        await self._backend.delete(key)

    async def clear_pattern(self, pattern: str):
        await self._backend.clear_pattern(pattern)


cache_service = CacheService()
