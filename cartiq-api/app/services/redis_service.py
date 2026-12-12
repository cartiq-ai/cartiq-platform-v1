import redis.asyncio as redis
import json
import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

class RedisService:
    def __init__(self):
        self.redis = None
        redis_host = os.getenv("REDIS_HOST", "localhost")
        redis_port = os.getenv("REDIS_PORT", "6379")
        redis_password = os.getenv("REDIS_PASSWORD", "")
        redis_db = os.getenv("REDIS_DB", "0")
        
        # Construct Redis URL with authentication if password is provided
        auth_part = f":{redis_password}@" if redis_password else ""
        self.redis_url = f"redis://{auth_part}{redis_host}:{redis_port}/{redis_db}"

    async def connect(self):
        """Connect to Redis"""
        if not self.redis:
            self.redis = redis.from_url(self.redis_url)
            await self.redis.ping()  # Test connection

    async def close(self):
        """Close Redis connection"""
        if self.redis:
            await self.redis.close()
            self.redis = None

    async def store_magic_link(self, token: str, email: str, expires_at: datetime) -> None:
        """Store magic link data in Redis"""
        await self.connect()
        magic_link_data = {
            "email": email,
            "expires_at": expires_at.isoformat(),
            "used_at": None
        }
        # Store with expiration
        await self.redis.setex(
            f"magic_link:{token}",
            int((expires_at - datetime.utcnow()).total_seconds()),
            json.dumps(magic_link_data)
        )

    async def get_magic_link(self, token: str) -> Optional[Dict[str, Any]]:
        """Get magic link data from Redis"""
        await self.connect()
        data = await self.redis.get(f"magic_link:{token}")
        if data:
            return json.loads(data)
        return None

    async def mark_magic_link_used(self, token: str) -> None:
        """Mark a magic link as used"""
        await self.connect()
        data = await self.get_magic_link(token)
        if data:
            data["used_at"] = datetime.utcnow().isoformat()
            # Update the data without changing expiration
            await self.redis.set(
                f"magic_link:{token}",
                json.dumps(data)
            )

# Global instance
redis_service = RedisService() 