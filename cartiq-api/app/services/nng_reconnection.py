"""
NNG Auto-Reconnection Wrapper

Provides automatic reconnection capabilities for NNG sockets,
handling connection failures gracefully with exponential backoff.
"""

import asyncio
import logging
import time
from typing import Optional, Any, Callable, Dict
import pynng

logger = logging.getLogger(__name__)


class ReconnectionPolicy:
    """Configuration for reconnection behavior."""

    def __init__(self,
                 max_retries: int = -1,  # -1 for infinite
                 initial_delay: float = 0.1,
                 max_delay: float = 30.0,
                 backoff_multiplier: float = 2.0,
                 jitter: bool = True):
        self.max_retries = max_retries
        self.initial_delay = initial_delay
        self.max_delay = max_delay
        self.backoff_multiplier = backoff_multiplier
        self.jitter = jitter

    def get_delay(self, attempt: int) -> float:
        """Calculate delay for the given attempt."""
        delay = min(self.initial_delay * (self.backoff_multiplier ** attempt), self.max_delay)

        if self.jitter:
            # Add 0-50% jitter to prevent thundering herd
            import random
            delay *= (0.5 + random.random() * 0.5)

        return delay


class NngSocketWrapper:
    """
    Auto-reconnecting wrapper for NNG sockets.
    Handles connection failures and provides transparent reconnection.
    """

    def __init__(self,
                 socket_type: type,
                 address: str,
                 connection_type: str = "dial",  # "dial" or "listen"
                 reconnection_policy: Optional[ReconnectionPolicy] = None):
        """
        Initialize socket wrapper.

        Args:
            socket_type: NNG socket class (e.g., pynng.Sub0)
            address: Address to connect/bind to
            connection_type: "dial" (connect) or "listen" (bind)
            reconnection_policy: Reconnection configuration
        """
        self.socket_type = socket_type
        self.address = address
        self.connection_type = connection_type
        self.policy = reconnection_policy or ReconnectionPolicy()

        # Socket state
        self.socket = None
        self._connected = False
        self._connecting = False
        self._shutdown = False

        # Reconnection tracking
        self._retry_count = 0
        self._last_failure = None

        # Callbacks
        self._on_connect_callbacks = []
        self._on_disconnect_callbacks = []

        # Connection lock
        self._connection_lock = asyncio.Lock()

    def add_connect_callback(self, callback: Callable):
        """Add callback for successful connections."""
        self._on_connect_callbacks.append(callback)

    def add_disconnect_callback(self, callback: Callable):
        """Add callback for disconnections."""
        self._on_disconnect_callbacks.append(callback)

    async def _create_and_connect(self):
        """Create socket and establish connection."""
        # Create new socket
        self.socket = self.socket_type()

        # Connect based on type
        if self.connection_type == "dial":
            self.socket.dial(self.address)
        elif self.connection_type == "listen":
            self.socket.listen(self.address)
        else:
            raise ValueError(f"Invalid connection type: {self.connection_type}")

        self._connected = True
        self._retry_count = 0
        logger.info(f"Connected {self.socket_type.__name__} to {self.address}")

        # Notify callbacks
        for callback in self._on_connect_callbacks:
            try:
                await callback(self.socket)
            except Exception as e:
                logger.error(f"Error in connect callback: {e}")

    async def _handle_disconnection(self, error: Exception):
        """Handle socket disconnection."""
        was_connected = self._connected
        self._connected = False
        self._last_failure = time.time()

        if was_connected:
            logger.warning(f"Socket disconnected: {error}")

            # Notify callbacks
            for callback in self._on_disconnect_callbacks:
                try:
                    await callback(error)
                except Exception as e:
                    logger.error(f"Error in disconnect callback: {e}")

        # Close existing socket
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
            self.socket = None

    async def ensure_connected(self):
        """Ensure socket is connected, reconnecting if necessary."""
        if self._shutdown:
            raise ConnectionError("Socket wrapper is shut down")

        if self._connected and self.socket:
            return

        async with self._connection_lock:
            # Double-check after acquiring lock
            if self._connected and self.socket:
                return

            if self._connecting:
                # Another coroutine is already connecting
                while self._connecting and not self._shutdown:
                    await asyncio.sleep(0.01)
                return

            self._connecting = True

            try:
                # Check retry limits
                if (self.policy.max_retries >= 0 and
                    self._retry_count >= self.policy.max_retries):
                    raise ConnectionError(f"Max retries ({self.policy.max_retries}) exceeded")

                # Calculate delay for this attempt
                delay = self.policy.get_delay(self._retry_count)
                if delay > 0 and self._retry_count > 0:
                    logger.info(f"Reconnection attempt {self._retry_count + 1} in {delay:.2f}s")
                    await asyncio.sleep(delay)

                # Attempt connection
                await self._create_and_connect()

            except Exception as e:
                self._retry_count += 1
                logger.error(f"Connection attempt {self._retry_count} failed: {e}")
                raise
            finally:
                self._connecting = False

    async def asend(self, data: bytes):
        """Send data with automatic reconnection."""
        while not self._shutdown:
            try:
                await self.ensure_connected()
                await self.socket.asend(data)
                return
            except Exception as e:
                await self._handle_disconnection(e)
                if self._shutdown:
                    raise

    async def arecv(self) -> bytes:
        """Receive data with automatic reconnection."""
        while not self._shutdown:
            try:
                await self.ensure_connected()
                return await self.socket.arecv()
            except Exception as e:
                await self._handle_disconnection(e)
                if self._shutdown:
                    raise

    def subscribe(self, topic: bytes):
        """Subscribe to topic (for Sub sockets)."""
        if hasattr(self.socket, 'subscribe'):
            self.socket.subscribe(topic)
        else:
            raise AttributeError(f"{self.socket_type} does not support subscribe")

    def unsubscribe(self, topic: bytes):
        """Unsubscribe from topic (for Sub sockets)."""
        if hasattr(self.socket, 'unsubscribe'):
            self.socket.unsubscribe(topic)
        else:
            raise AttributeError(f"{self.socket_type} does not support unsubscribe")

    @property
    def is_connected(self) -> bool:
        """Check if socket is currently connected."""
        return self._connected

    async def close(self):
        """Close the socket wrapper."""
        self._shutdown = True

        async with self._connection_lock:
            if self.socket:
                try:
                    self.socket.close()
                except:
                    pass
                self.socket = None

            self._connected = False

        logger.info(f"Socket wrapper closed: {self.address}")


class ReconnectingPublisher:
    """Auto-reconnecting NNG publisher."""

    def __init__(self, address: str, reconnection_policy: Optional[ReconnectionPolicy] = None):
        self.wrapper = NngSocketWrapper(
            socket_type=pynng.Pub0,
            address=address,
            connection_type="listen",
            reconnection_policy=reconnection_policy
        )

    async def publish(self, topic: str, data: bytes):
        """Publish message with topic."""
        message = f"{topic}:".encode() + data
        await self.wrapper.asend(message)

    async def close(self):
        """Close publisher."""
        await self.wrapper.close()


class ReconnectingSubscriber:
    """Auto-reconnecting NNG subscriber."""

    def __init__(self, address: str, reconnection_policy: Optional[ReconnectionPolicy] = None):
        self.wrapper = NngSocketWrapper(
            socket_type=pynng.Sub0,
            address=address,
            connection_type="dial",
            reconnection_policy=reconnection_policy
        )
        self._subscriptions = set()

        # Re-subscribe on reconnection
        self.wrapper.add_connect_callback(self._resubscribe)

    async def _resubscribe(self, socket):
        """Re-subscribe to topics after reconnection."""
        for topic in self._subscriptions:
            socket.subscribe(topic)
        if self._subscriptions:
            logger.info(f"Re-subscribed to {len(self._subscriptions)} topics")

    def subscribe(self, topic: bytes):
        """Subscribe to topic."""
        self._subscriptions.add(topic)
        if self.wrapper.is_connected:
            self.wrapper.subscribe(topic)

    def unsubscribe(self, topic: bytes):
        """Unsubscribe from topic."""
        self._subscriptions.discard(topic)
        if self.wrapper.is_connected:
            self.wrapper.unsubscribe(topic)

    async def receive(self) -> tuple[str, bytes]:
        """Receive message and parse topic."""
        raw_msg = await self.wrapper.arecv()
        msg_str = raw_msg.decode()

        if ':' not in msg_str:
            raise ValueError(f"Invalid message format: {msg_str}")

        topic, data = msg_str.split(':', 1)
        return topic, data.encode()

    async def close(self):
        """Close subscriber."""
        await self.wrapper.close()


# Connection health monitor
class ConnectionHealthMonitor:
    """Monitors connection health and provides statistics."""

    def __init__(self):
        self.connections: Dict[str, NngSocketWrapper] = {}
        self._monitor_task = None
        self._shutdown = False

    def register_connection(self, name: str, wrapper: NngSocketWrapper):
        """Register a connection for monitoring."""
        self.connections[name] = wrapper

    def unregister_connection(self, name: str):
        """Unregister a connection."""
        self.connections.pop(name, None)

    async def start_monitoring(self, interval: float = 10.0):
        """Start connection health monitoring."""
        self._monitor_task = asyncio.create_task(self._monitor_loop(interval))

    async def _monitor_loop(self, interval: float):
        """Monitor connections periodically."""
        while not self._shutdown:
            try:
                stats = self.get_health_stats()
                if stats["total_connections"] > 0:
                    logger.info(f"Connection health: {stats}")

                await asyncio.sleep(interval)
            except Exception as e:
                logger.error(f"Error in connection monitor: {e}")
                await asyncio.sleep(1)

    def get_health_stats(self) -> Dict[str, Any]:
        """Get connection health statistics."""
        connected = sum(1 for w in self.connections.values() if w.is_connected)
        total = len(self.connections)

        return {
            "total_connections": total,
            "connected": connected,
            "disconnected": total - connected,
            "connection_details": {
                name: {
                    "connected": wrapper.is_connected,
                    "retry_count": wrapper._retry_count,
                    "last_failure": wrapper._last_failure
                }
                for name, wrapper in self.connections.items()
            }
        }

    async def close(self):
        """Close the health monitor."""
        self._shutdown = True
        if self._monitor_task:
            self._monitor_task.cancel()
            try:
                await self._monitor_task
            except asyncio.CancelledError:
                pass


# Global health monitor instance
health_monitor = ConnectionHealthMonitor()