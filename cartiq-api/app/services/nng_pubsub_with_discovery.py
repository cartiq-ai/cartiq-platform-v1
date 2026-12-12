"""
NNG Pub/Sub with Discovery Protocol

Complete pub/sub system using NNG with automatic service discovery.
Provides Redis pub/sub compatibility while using NNG for performance.
"""

import asyncio
import json
import logging
import os
import uuid
from typing import Dict, Any, Optional, AsyncGenerator
from datetime import datetime
import aiofiles
from pathlib import Path

from .nng_discovery import discovery_service, ServiceAnnouncement
from .nng_reconnection import (
    ReconnectingPublisher,
    ReconnectingSubscriber,
    ReconnectionPolicy,
    health_monitor,
)

logger = logging.getLogger(__name__)


class NngPubSubPublisher:
    """
    NNG Publisher with automatic discovery registration.
    Publishes messages and registers itself for discovery.
    """

    def __init__(
        self,
        service_id: str = None,
        address: str = None,
        log_dir: str = None,
        auto_register: bool = True,
    ):
        """
        Initialize NNG publisher with discovery.

        Args:
            service_id: Unique service identifier
            address: Address to bind publisher socket
            log_dir: Directory for message persistence
            auto_register: Automatically register with discovery service
        """
        self.service_id = service_id or f"pubsub-publisher-{uuid.uuid4().hex[:8]}"
        self.address = address or self._get_default_address()
        self.auto_register = auto_register

        # Message persistence
        self.log_dir = Path(log_dir or os.getenv("CHANNEL_LOGS", "logs/nng_pubsub"))
        self.log_dir.mkdir(parents=True, exist_ok=True)

        # Publisher socket with reconnection
        self.publisher = None
        self._initialized = False

    def _get_default_address(self) -> str:
        """Get default publisher address."""
        base_port = int(os.getenv("NNG_PUBSUB_BASE_PORT", "5570"))
        # Use service ID hash to get consistent port
        port_offset = hash(self.service_id) % 1000
        return f"tcp://0.0.0.0:{base_port + port_offset}"

    async def initialize(self):
        """Initialize publisher and register with discovery."""
        if self._initialized:
            return

        # Create reconnecting publisher
        reconnection_policy = ReconnectionPolicy(
            initial_delay=0.1, max_delay=5.0, backoff_multiplier=1.5
        )

        self.publisher = ReconnectingPublisher(
            address=self.address, reconnection_policy=reconnection_policy
        )

        # Register with health monitor
        health_monitor.register_connection(
            f"publisher-{self.service_id}", self.publisher.wrapper
        )

        # Register with discovery service if enabled
        if self.auto_register:
            await discovery_service.register_service(
                service_type="pubsub-publisher",
                address=self.address,
                service_id=self.service_id,
                metadata={
                    "type": "nng-publisher",
                    "version": "1.0",
                    "supports": ["topic-filtering", "message-persistence"],
                },
            )

        self._initialized = True
        logger.info(f"NNG Publisher initialized: {self.service_id} at {self.address}")

    async def publish(self, channel: str, message: Dict[str, Any]):
        """
        Publish message to channel.

        Args:
            channel: Channel name (e.g., "task:123")
            message: Message data to publish
        """
        if not self._initialized:
            await self.initialize()

        try:
            # Serialize message
            message_data = json.dumps(message).encode()

            # Publish via NNG
            await self.publisher.publish(channel, message_data)

            # Log message for persistence/replay
            await self._log_message(channel, message)

            logger.debug(f"Published to {channel}: {message}")

        except Exception as e:
            logger.error(f"Error publishing to {channel}: {e}")
            raise

    async def _log_message(self, channel: str, message: Dict[str, Any]):
        """Log message for persistence (same as Redis version)."""
        log_path = self._get_log_file_path(channel)
        async with aiofiles.open(log_path, "a") as f:
            await f.write(json.dumps(message) + "\n")

    def _get_log_file_path(self, channel: str) -> Path:
        """Get log file path for channel."""
        return self.log_dir / f"{channel.replace(':', '_')}.log"

    async def replay_messages(
        self, channel: str
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Replay messages from log file."""
        log_path = self._get_log_file_path(channel)
        if not log_path.exists():
            return

        async with aiofiles.open(log_path, "r") as f:
            async for line in f:
                try:
                    message = json.loads(line.strip())
                    yield message
                except json.JSONDecodeError:
                    logger.error(f"Failed to parse log message: {line}")

    async def close(self):
        """Close publisher and unregister from discovery."""
        if self.auto_register:
            await discovery_service.unregister_service(self.service_id)

        if self.publisher:
            health_monitor.unregister_connection(f"publisher-{self.service_id}")
            await self.publisher.close()

        self._initialized = False
        logger.info(f"NNG Publisher closed: {self.service_id}")


class NngPubSubSubscriber:
    """
    NNG Subscriber with automatic publisher discovery.
    Discovers publishers and subscribes to channels automatically.
    """

    def __init__(self, subscriber_id: str = None, discovery_timeout: float = 30.0):
        """
        Initialize NNG subscriber with discovery.

        Args:
            subscriber_id: Unique subscriber identifier
            discovery_timeout: Time to wait for publisher discovery
        """
        self.subscriber_id = (
            subscriber_id or f"pubsub-subscriber-{uuid.uuid4().hex[:8]}"
        )
        self.discovery_timeout = discovery_timeout

        # Current subscriber connection
        self.subscriber = None
        self.current_publisher = None

        # Discovery state
        self._discovery_task = None
        self._shutdown = False

    async def _discover_publisher(self) -> Optional[ServiceAnnouncement]:
        """Discover an available publisher."""
        logger.info("Discovering pubsub publishers...")

        # Wait for publisher to become available
        publisher = await discovery_service.wait_for_service(
            service_type="pubsub-publisher", timeout=self.discovery_timeout
        )

        if publisher:
            logger.info(
                f"Discovered publisher: {publisher.service_id} at {publisher.address}"
            )
            return publisher
        else:
            logger.warning(f"No publisher found within {self.discovery_timeout}s")
            return None

    async def _connect_to_publisher(self, publisher: ServiceAnnouncement):
        """Connect to a specific publisher."""
        if self.subscriber:
            await self.subscriber.close()

        # Create reconnecting subscriber
        reconnection_policy = ReconnectionPolicy(
            initial_delay=0.1, max_delay=10.0, backoff_multiplier=2.0
        )

        self.subscriber = ReconnectingSubscriber(
            address=publisher.address, reconnection_policy=reconnection_policy
        )

        self.current_publisher = publisher

        # Register with health monitor
        health_monitor.register_connection(
            f"subscriber-{self.subscriber_id}", self.subscriber.wrapper
        )

        logger.info(
            f"Connected to publisher {publisher.service_id} at {publisher.address}"
        )

    async def _start_discovery_monitoring(self):
        """Monitor for publisher changes."""
        self._discovery_task = asyncio.create_task(self._discovery_monitor())

    async def _discovery_monitor(self):
        """Monitor for publisher availability and changes."""
        while not self._shutdown:
            try:
                if (
                    not self.current_publisher
                    or not self.subscriber
                    or not self.subscriber.wrapper.is_connected
                ):
                    # Need to find/reconnect to publisher
                    publisher = await self._discover_publisher()
                    if publisher:
                        await self._connect_to_publisher(publisher)

                await asyncio.sleep(10)  # Check every 10 seconds

            except Exception as e:
                logger.error(f"Error in discovery monitor: {e}")
                await asyncio.sleep(5)

    async def subscribe(self, channel: str) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Subscribe to channel with automatic discovery.

        Args:
            channel: Channel to subscribe to

        Yields:
            Message dictionaries
        """
        # Start discovery monitoring if not started
        if not self._discovery_task:
            await self._start_discovery_monitoring()

        # Ensure we're connected to a publisher
        if not self.subscriber:
            publisher = await self._discover_publisher()
            if not publisher:
                raise ConnectionError("No publishers available")
            await self._connect_to_publisher(publisher)

        # Subscribe to the channel
        self.subscriber.subscribe(channel.encode())
        logger.info(f"Subscribed to channel: {channel}")

        try:
            # First replay historical messages
            if self.current_publisher:
                # Create temporary publisher client for replay
                temp_publisher = NngPubSubPublisher(auto_register=False)
                async for message in temp_publisher.replay_messages(channel):
                    yield message

            # Then receive live messages
            while not self._shutdown:
                try:
                    topic, data = await self.subscriber.receive()
                    if topic == channel:
                        message = json.loads(data.decode())
                        yield message

                except asyncio.TimeoutError:
                    continue
                except Exception as e:
                    logger.error(f"Error receiving message: {e}")
                    # Try to reconnect
                    await asyncio.sleep(1)

        except Exception as e:
            logger.error(f"Error in subscription to {channel}: {e}")
            raise
        finally:
            if self.subscriber:
                self.subscriber.unsubscribe(channel.encode())

    async def get_message(self, timeout: float = 1.0) -> Optional[Dict[str, Any]]:
        """Get next message with timeout."""
        if not self.subscriber:
            return None

        try:
            topic, data = await asyncio.wait_for(
                self.subscriber.receive(), timeout=timeout
            )
            return json.loads(data.decode())
        except asyncio.TimeoutError:
            return None
        except Exception as e:
            logger.error(f"Error getting message: {e}")
            return None

    async def close(self):
        """Close subscriber and stop discovery."""
        self._shutdown = True

        if self._discovery_task:
            self._discovery_task.cancel()
            try:
                await self._discovery_task
            except asyncio.CancelledError:
                pass

        if self.subscriber:
            health_monitor.unregister_connection(f"subscriber-{self.subscriber_id}")
            await self.subscriber.close()

        logger.info(f"NNG Subscriber closed: {self.subscriber_id}")


class NngPubSubService:
    """
    Complete NNG Pub/Sub service with discovery.
    Provides Redis-compatible interface with NNG performance.
    """

    def __init__(self):
        self.publisher = None
        self.subscriber = None
        self._initialized = False

    async def initialize(self):
        """Initialize the pub/sub service."""
        if self._initialized:
            return

        # Initialize discovery service
        await discovery_service.initialize()

        # Start health monitoring
        await health_monitor.start_monitoring()

        self._initialized = True
        logger.info("NNG Pub/Sub Service initialized")

    async def _ensure_publisher(self):
        """Ensure publisher is available."""
        if not self.publisher:
            self.publisher = NngPubSubPublisher()
            await self.publisher.initialize()

    async def _ensure_subscriber(self):
        """Ensure subscriber is available."""
        if not self.subscriber:
            self.subscriber = NngPubSubSubscriber()

    async def connect(self):
        """Connect to pub/sub system (compatibility method)."""
        await self.initialize()

    async def publish(self, channel: str, message: Dict[str, Any]):
        """Publish message to channel."""
        if not self._initialized:
            await self.initialize()

        await self._ensure_publisher()
        await self.publisher.publish(channel, message)

    async def subscribe(self, channel: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Subscribe to channel and yield messages."""
        if not self._initialized:
            await self.initialize()

        await self._ensure_subscriber()
        async for message in self.subscriber.subscribe(channel):
            yield message

    async def get_message(self, timeout: float = 1.0) -> Optional[Dict[str, Any]]:
        """Get message with timeout."""
        if not self.subscriber:
            return None
        return await self.subscriber.get_message(timeout)

    async def replay_messages(
        self, channel: str
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Replay messages from log."""
        await self._ensure_publisher()
        async for message in self.publisher.replay_messages(channel):
            yield message

    async def close(self):
        """Close pub/sub service."""
        if self.publisher:
            await self.publisher.close()
            self.publisher = None
        if self.subscriber:
            await self.subscriber.close()
            self.subscriber = None

        await health_monitor.close()
        await discovery_service.close()

        self._initialized = False


# Global service instance for compatibility
nng_pubsub_service = NngPubSubService()
