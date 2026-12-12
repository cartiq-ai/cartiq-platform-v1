"""
NNG Pub/Sub Redis Compatibility Layer

Drop-in replacement for redis_pubsub.py that uses NNG with discovery protocol.
Maintains exact same API for seamless migration.
"""

import asyncio
import json
import logging
import os
from typing import Dict, Any, Optional, AsyncGenerator
from pathlib import Path

from .nng_pubsub_with_discovery import nng_pubsub_service

logger = logging.getLogger(__name__)


class NngPubSub:
    """
    Redis pub/sub compatibility layer using NNG with discovery.

    This class provides the exact same interface as the original RedisPubSub class,
    allowing for seamless migration from Redis to NNG-based pub/sub.
    """

    def __init__(self):
        self.service = nng_pubsub_service
        self._is_connected = False
        self._connection_lock = asyncio.Lock()

        # Configuration from environment (maintaining Redis compatibility)
        self.log_dir = Path(os.getenv("CHANNEL_LOGS", "logs/nng_pubsub"))
        self.log_dir.mkdir(parents=True, exist_ok=True)

    async def connect(self):
        """Connect to the NNG pub/sub system."""
        async with self._connection_lock:
            if self._is_connected:
                return

            try:
                await self.service.initialize()
                self._is_connected = True
                logger.info("Connected to NNG pub/sub system")
            except Exception as e:
                logger.error(f"Failed to connect to NNG pub/sub: {e}")
                raise

    async def publish(self, channel: str, message: Dict[str, Any]):
        """
        Publish a message to a channel.

        Args:
            channel: Channel name (e.g., "task:123")
            message: Message data to publish
        """
        if not self._is_connected:
            await self.connect()

        try:
            await self.service.publish(channel, message)
            logger.debug(f"Published message to channel {channel}: {message}")
        except Exception as e:
            logger.error(f"Error publishing message: {e}")
            await self._handle_connection_error()
            raise

    async def subscribe(self, channel: str) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Subscribe to a channel and replay historical messages.

        Args:
            channel: Channel name to subscribe to

        Yields:
            Message dictionaries
        """
        if not self._is_connected:
            await self.connect()

        try:
            # Use the NNG service's subscribe method which handles replay automatically
            async for message in self.service.subscribe(channel):
                yield message

        except Exception as e:
            logger.error(f"Error subscribing to channel: {e}")
            await self._handle_connection_error()
            raise

    async def get_message(self, timeout: float = 1.0) -> Optional[Dict[str, Any]]:
        """
        Get the next message from subscribed channels with a timeout.

        Args:
            timeout: Timeout in seconds

        Returns:
            Message dict or None if timeout
        """
        if not self._is_connected:
            await self.connect()

        try:
            return await self.service.get_message(timeout)
        except Exception as e:
            logger.error(f"Error getting message: {e}")
            await self._handle_connection_error()
            return None

    async def replay_messages(self, channel: str) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Replay all messages from a channel's log file.

        Args:
            channel: Channel name

        Yields:
            Historical message dictionaries
        """
        if not self._is_connected:
            await self.connect()

        try:
            async for message in self.service.replay_messages(channel):
                yield message
        except Exception as e:
            logger.error(f"Error replaying messages for {channel}: {e}")

    async def _handle_connection_error(self):
        """Handle connection errors by marking as disconnected."""
        self._is_connected = False
        logger.warning("NNG pub/sub connection lost, will reconnect on next operation")

    async def close(self):
        """Close NNG pub/sub connections."""
        try:
            await self.service.close()
            self._is_connected = False
            logger.info("Closed NNG pub/sub connections")
        except Exception as e:
            logger.error(f"Error closing NNG pub/sub: {e}")

    # Additional methods for compatibility with existing usage patterns

    async def _cleanup(self):
        """Clean up connections (compatibility method)."""
        await self.close()

    @property
    def is_connected(self) -> bool:
        """Check if connected (compatibility property)."""
        return self._is_connected


# Global instance - drop-in replacement for redis_pubsub
nng_pubsub = NngPubSub()


# For backwards compatibility, also provide the old name
class RedisPubSub(NngPubSub):
    """
    Backwards compatibility alias.

    This allows existing code that imports RedisPubSub to work unchanged
    while actually using the NNG implementation.
    """

    def __init__(self):
        super().__init__()
        logger.info("Using NNG pub/sub implementation (Redis compatibility mode)")


# Migration helper functions
async def migrate_from_redis_pubsub():
    """
    Helper function to migrate from Redis pub/sub to NNG.

    This can be called during application startup to ensure
    smooth transition from Redis to NNG pub/sub.
    """
    logger.info("Migrating from Redis pub/sub to NNG pub/sub with discovery")

    # Initialize the NNG pub/sub system
    await nng_pubsub.connect()

    logger.info("Migration to NNG pub/sub completed successfully")


def get_pubsub_stats() -> Dict[str, Any]:
    """Get pub/sub system statistics."""
    from .nng_reconnection import health_monitor

    if nng_pubsub._is_connected:
        return {
            "backend": "nng-with-discovery",
            "connected": True,
            "health_stats": health_monitor.get_health_stats()
        }
    else:
        return {
            "backend": "nng-with-discovery",
            "connected": False
        }


# Environment-based configuration
def configure_nng_pubsub():
    """Configure NNG pub/sub from environment variables."""

    # Discovery service configuration
    discovery_address = os.getenv("NNG_DISCOVERY_ADDRESS", "tcp://127.0.0.1:5560")
    os.environ["NNG_DISCOVERY_ADDRESS"] = discovery_address

    # Pub/sub configuration
    pubsub_base_port = os.getenv("NNG_PUBSUB_BASE_PORT", "5570")
    os.environ["NNG_PUBSUB_BASE_PORT"] = pubsub_base_port

    # Logging configuration
    channel_logs = os.getenv("CHANNEL_LOGS", "logs/nng_pubsub")
    os.environ["CHANNEL_LOGS"] = channel_logs

    logger.info(f"Configured NNG pub/sub: discovery={discovery_address}, base_port={pubsub_base_port}")


# Call configuration on import
configure_nng_pubsub()