"""
NNG Service Discovery Protocol

Uses the NNG Bus pattern to implement automatic service discovery for pub/sub.
Services announce themselves on a discovery bus, and clients discover them automatically.
"""

import asyncio
import json
import logging
import os
import time
import uuid
from typing import Dict, Any, Optional, Set, Callable
from datetime import datetime, timedelta
import pynng

logger = logging.getLogger(__name__)


class ServiceAnnouncement:
    """Service announcement message format."""

    def __init__(self, service_id: str, service_type: str, address: str,
                 metadata: Optional[Dict[str, Any]] = None):
        self.service_id = service_id
        self.service_type = service_type  # e.g., "pubsub-publisher"
        self.address = address
        self.metadata = metadata or {}
        self.timestamp = time.time()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "service_id": self.service_id,
            "service_type": self.service_type,
            "address": self.address,
            "metadata": self.metadata,
            "timestamp": self.timestamp,
            "action": "announce"
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ServiceAnnouncement':
        return cls(
            service_id=data["service_id"],
            service_type=data["service_type"],
            address=data["address"],
            metadata=data.get("metadata", {}),
        )


class ServiceRegistry:
    """In-memory registry of discovered services."""

    def __init__(self, service_ttl: int = 30):
        self.services: Dict[str, ServiceAnnouncement] = {}
        self.service_ttl = service_ttl
        self._callbacks: Dict[str, Set[Callable]] = {}

    def register_service(self, announcement: ServiceAnnouncement):
        """Register a service."""
        old_service = self.services.get(announcement.service_id)
        self.services[announcement.service_id] = announcement

        # Notify callbacks for this service type
        service_type = announcement.service_type
        if service_type in self._callbacks:
            for callback in self._callbacks[service_type]:
                try:
                    callback("register", announcement, old_service)
                except Exception as e:
                    logger.error(f"Error in service callback: {e}")

        logger.info(f"Registered service: {announcement.service_id} ({announcement.service_type}) at {announcement.address}")

    def unregister_service(self, service_id: str):
        """Unregister a service."""
        if service_id in self.services:
            announcement = self.services.pop(service_id)

            # Notify callbacks
            service_type = announcement.service_type
            if service_type in self._callbacks:
                for callback in self._callbacks[service_type]:
                    try:
                        callback("unregister", announcement, None)
                    except Exception as e:
                        logger.error(f"Error in service callback: {e}")

            logger.info(f"Unregistered service: {service_id}")

    def get_services(self, service_type: str) -> Dict[str, ServiceAnnouncement]:
        """Get all services of a specific type."""
        return {
            service_id: announcement
            for service_id, announcement in self.services.items()
            if announcement.service_type == service_type
        }

    def get_service(self, service_id: str) -> Optional[ServiceAnnouncement]:
        """Get a specific service."""
        return self.services.get(service_id)

    def cleanup_expired_services(self):
        """Remove services that haven't sent heartbeats."""
        current_time = time.time()
        expired_services = []

        for service_id, announcement in self.services.items():
            if current_time - announcement.timestamp > self.service_ttl:
                expired_services.append(service_id)

        for service_id in expired_services:
            self.unregister_service(service_id)

        return len(expired_services)

    def add_callback(self, service_type: str, callback: Callable):
        """Add callback for service changes."""
        if service_type not in self._callbacks:
            self._callbacks[service_type] = set()
        self._callbacks[service_type].add(callback)

    def remove_callback(self, service_type: str, callback: Callable):
        """Remove callback for service changes."""
        if service_type in self._callbacks:
            self._callbacks[service_type].discard(callback)


class NngDiscoveryService:
    """
    NNG-based service discovery using Bus pattern.
    Handles service announcements, heartbeats, and client discovery.
    """

    def __init__(self,
                 discovery_address: str = None,
                 heartbeat_interval: int = 10,
                 service_ttl: int = 30):
        """
        Initialize discovery service.

        Args:
            discovery_address: Address for discovery bus
            heartbeat_interval: Seconds between heartbeats
            service_ttl: Seconds before service expires
        """
        self.discovery_address = discovery_address or os.getenv("NNG_DISCOVERY_ADDRESS", "tcp://127.0.0.1:5560")
        self.heartbeat_interval = heartbeat_interval
        self.service_ttl = service_ttl

        # Bus socket for discovery communication
        self.bus_socket = None
        self._initialized = False

        # Service registry
        self.registry = ServiceRegistry(service_ttl)

        # Background tasks
        self._discovery_task = None
        self._heartbeat_task = None
        self._cleanup_task = None
        self._shutdown = False

        # This node's registered services
        self._local_services: Dict[str, ServiceAnnouncement] = {}

    async def initialize(self):
        """Initialize the discovery service."""
        if self._initialized:
            return

        # Create Bus socket for discovery
        self.bus_socket = pynng.Bus0()

        try:
            # Try to listen first (primary discovery node)
            self.bus_socket.listen(self.discovery_address)
            logger.info(f"Discovery service listening on {self.discovery_address}")
        except pynng.exceptions.AddressInUse:
            # Address in use, connect as secondary node
            self.bus_socket.dial(self.discovery_address)
            logger.info(f"Discovery service connected to {self.discovery_address}")
        except Exception as e:
            # If listen fails, try to dial
            try:
                self.bus_socket.dial(self.discovery_address)
                logger.info(f"Discovery service connected to {self.discovery_address}")
            except Exception as e2:
                logger.error(f"Failed to connect to discovery service: {e2}")
                raise

        # Start background tasks
        self._discovery_task = asyncio.create_task(self._discovery_listener())
        self._heartbeat_task = asyncio.create_task(self._heartbeat_sender())
        self._cleanup_task = asyncio.create_task(self._cleanup_expired())

        self._initialized = True
        logger.info("Discovery service initialized")

    async def register_service(self, service_type: str, address: str,
                              service_id: str = None, metadata: Dict[str, Any] = None) -> str:
        """
        Register a service for discovery.

        Args:
            service_type: Type of service (e.g., "pubsub-publisher")
            address: Service address
            service_id: Optional service ID (generated if not provided)
            metadata: Optional service metadata

        Returns:
            Service ID
        """
        if not self._initialized:
            await self.initialize()

        service_id = service_id or f"{service_type}-{uuid.uuid4().hex[:8]}"

        announcement = ServiceAnnouncement(
            service_id=service_id,
            service_type=service_type,
            address=address,
            metadata=metadata
        )

        # Store locally
        self._local_services[service_id] = announcement

        # Announce to discovery bus
        await self._send_announcement(announcement)

        logger.info(f"Registered service: {service_id} ({service_type}) at {address}")
        return service_id

    async def unregister_service(self, service_id: str):
        """Unregister a service."""
        if service_id in self._local_services:
            announcement = self._local_services.pop(service_id)

            # Send deregistration message
            message = {
                "action": "unregister",
                "service_id": service_id,
                "timestamp": time.time()
            }

            await self._send_message(message)
            logger.info(f"Unregistered service: {service_id}")

    async def discover_services(self, service_type: str) -> Dict[str, ServiceAnnouncement]:
        """Discover services of a specific type."""
        if not self._initialized:
            await self.initialize()

        return self.registry.get_services(service_type)

    async def wait_for_service(self, service_type: str, timeout: float = 30.0) -> Optional[ServiceAnnouncement]:
        """
        Wait for a service of the specified type to become available.

        Args:
            service_type: Type of service to wait for
            timeout: Maximum time to wait

        Returns:
            Service announcement or None if timeout
        """
        if not self._initialized:
            await self.initialize()

        # Check if service already exists
        services = self.registry.get_services(service_type)
        if services:
            return next(iter(services.values()))

        # Wait for service to appear
        found_service = None
        event = asyncio.Event()

        def service_callback(action: str, announcement: ServiceAnnouncement, old_announcement):
            nonlocal found_service
            if action == "register" and announcement.service_type == service_type:
                found_service = announcement
                event.set()

        self.registry.add_callback(service_type, service_callback)

        try:
            await asyncio.wait_for(event.wait(), timeout=timeout)
            return found_service
        except asyncio.TimeoutError:
            return None
        finally:
            self.registry.remove_callback(service_type, service_callback)

    async def _discovery_listener(self):
        """Listen for discovery messages on the bus."""
        while not self._shutdown:
            try:
                # Receive discovery message
                msg = await asyncio.wait_for(
                    self.bus_socket.arecv(),
                    timeout=1.0
                )

                data = json.loads(msg.decode())
                await self._handle_discovery_message(data)

            except asyncio.TimeoutError:
                continue
            except Exception as e:
                if not self._shutdown:
                    logger.error(f"Error in discovery listener: {e}")
                    await asyncio.sleep(1)

    async def _handle_discovery_message(self, data: Dict[str, Any]):
        """Handle incoming discovery message."""
        action = data.get("action")

        if action == "announce":
            announcement = ServiceAnnouncement.from_dict(data)
            # Update timestamp to current time for TTL tracking
            announcement.timestamp = time.time()
            self.registry.register_service(announcement)

        elif action == "unregister":
            service_id = data.get("service_id")
            if service_id:
                self.registry.unregister_service(service_id)

        elif action == "heartbeat":
            service_id = data.get("service_id")
            service = self.registry.get_service(service_id)
            if service:
                service.timestamp = time.time()  # Update heartbeat

    async def _heartbeat_sender(self):
        """Send periodic heartbeats for local services."""
        while not self._shutdown:
            try:
                # Send heartbeats for all local services
                for service_id, announcement in self._local_services.items():
                    message = {
                        "action": "heartbeat",
                        "service_id": service_id,
                        "timestamp": time.time()
                    }
                    await self._send_message(message)

                await asyncio.sleep(self.heartbeat_interval)

            except Exception as e:
                if not self._shutdown:
                    logger.error(f"Error sending heartbeats: {e}")
                    await asyncio.sleep(1)

    async def _cleanup_expired(self):
        """Periodically clean up expired services."""
        while not self._shutdown:
            try:
                expired_count = self.registry.cleanup_expired_services()
                if expired_count > 0:
                    logger.info(f"Cleaned up {expired_count} expired services")

                await asyncio.sleep(self.heartbeat_interval)

            except Exception as e:
                if not self._shutdown:
                    logger.error(f"Error in cleanup task: {e}")
                    await asyncio.sleep(1)

    async def _send_announcement(self, announcement: ServiceAnnouncement):
        """Send service announcement."""
        await self._send_message(announcement.to_dict())

    async def _send_message(self, message: Dict[str, Any]):
        """Send message on discovery bus."""
        try:
            await self.bus_socket.asend(json.dumps(message).encode())
        except Exception as e:
            logger.error(f"Error sending discovery message: {e}")

    async def close(self):
        """Close the discovery service."""
        logger.info("Shutting down discovery service...")
        self._shutdown = True

        # Unregister all local services
        for service_id in list(self._local_services.keys()):
            await self.unregister_service(service_id)

        # Cancel background tasks
        for task in [self._discovery_task, self._heartbeat_task, self._cleanup_task]:
            if task:
                task.cancel()
                try:
                    await task
                except asyncio.CancelledError:
                    pass

        # Close socket
        if self.bus_socket:
            self.bus_socket.close()

        self._initialized = False
        logger.info("Discovery service shut down")


# Global discovery service instance
discovery_service = NngDiscoveryService()