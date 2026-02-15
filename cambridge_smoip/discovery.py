"""Device discovery functionality."""

import asyncio
import socket
from typing import Optional, List

from aiostreammagic import StreamMagicClient, StreamMagicConnectionError, StreamMagicError

from .models import DeviceInfo, DiscoveryMethod


class UPnPDiscovery:
    """UPnP device discovery for Cambridge Audio devices."""

    MULTICAST_GROUP = "239.255.255.250"
    MULTICAST_PORT = 1900

    DISCOVERY_MESSAGE = (
        "M-SEARCH * HTTP/1.1\r\n"
        "HOST: 239.255.255.250:1900\r\n"
        "MAN: \"ssdp:discover\"\r\n"
        "MX: 3\r\n"
        "ST: urn:schemas-upnp-org:device:MediaRenderer:1\r\n"
        "\r\n"
    )

    @staticmethod
    async def discover(timeout: float = 5.0) -> List[DeviceInfo]:
        """Discover Cambridge Audio devices via UPnP.

        Args:
            timeout: Discovery timeout in seconds

        Returns:
            List of discovered devices
        """
        devices = []

        try:
            # Create UDP socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.settimeout(timeout)

            # Send discovery message
            sock.sendto(
                UPnPDiscovery.DISCOVERY_MESSAGE.encode(),
                (UPnPDiscovery.MULTICAST_GROUP, UPnPDiscovery.MULTICAST_PORT),
            )

            # Receive responses
            start_time = asyncio.get_event_loop().time()
            while asyncio.get_event_loop().time() - start_time < timeout:
                try:
                    data, addr = sock.recvfrom(4096)
                    response = data.decode("utf-8", errors="ignore")

                    device = UPnPDiscovery._parse_upnp_response(response, addr[0])
                    if device:
                        # Try to verify it's a Cambridge Audio device
                        if "cambridge" in device.name.lower():
                            device.discovery_method = DiscoveryMethod.UPNP
                            devices.append(device)

                except socket.timeout:
                    break
                except Exception:
                    continue

            sock.close()

        except Exception:
            # If UPnP discovery fails, return empty list
            pass

        return devices

    @staticmethod
    def _parse_upnp_response(response: str, ip_address: str) -> Optional[DeviceInfo]:
        """Parse UPnP discovery response."""
        lines = response.split("\r\n")
        location = None
        server = None

        for line in lines:
            line = line.strip()
            if line.lower().startswith("location:"):
                location = line.split(":", 1)[1].strip()
            elif line.lower().startswith("server:"):
                server = line.split(":", 1)[1].strip()

        if not location:
            return None

        # Extract model name from server string if available
        name = "Unknown Cambridge Audio Device"
        if server:
            if "Cambridge Audio" in server:
                name = server

        return DeviceInfo(
            ip_address=ip_address,
            port=80,
            name=name,
            discovery_method=DiscoveryMethod.UPNP,
        )


async def discover_devices(timeout: float = 5.0) -> List[DeviceInfo]:
    """Discover Cambridge Audio devices.

    Args:
        timeout: Discovery timeout in seconds

    Returns:
        List of discovered devices
    """
    return await UPnPDiscovery.discover(timeout)


async def verify_device(host: str, timeout: float = 5.0) -> Optional[DeviceInfo]:
    """Verify a device at a specific IP address.

    Attempts to connect and retrieve device info.

    Args:
        host: IP address or hostname
        timeout: Connection timeout in seconds

    Returns:
        DeviceInfo if device is valid, None otherwise
    """
    try:
        client = StreamMagicClient(host)
        await client.connect()

        info = await client.get_info()
        device_info = DeviceInfo.from_info(host, info)

        await client.disconnect()

        return device_info
    except (StreamMagicConnectionError, StreamMagicError, asyncio.TimeoutError):
        return None
