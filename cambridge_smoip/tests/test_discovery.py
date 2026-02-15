"""Tests for device discovery functionality."""

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from cambridge_smoip.discovery import UPnPDiscovery, discover_devices, verify_device
from cambridge_smoip.models import DeviceInfo, DiscoveryMethod


class TestUPnPDiscovery:
    """Tests for UPnPDiscovery class."""

    def test_multicast_constants(self):
        """Test that UPnP multicast constants are correct."""
        assert UPnPDiscovery.MULTICAST_GROUP == "239.255.255.250"
        assert UPnPDiscovery.MULTICAST_PORT == 1900

    def test_discovery_message_format(self):
        """Test that discovery message is properly formatted."""
        msg = UPnPDiscovery.DISCOVERY_MESSAGE
        assert "M-SEARCH * HTTP/1.1" in msg
        assert "HOST: 239.255.255.250:1900" in msg
        assert 'MAN: "ssdp:discover"' in msg
        assert "ST: urn:schemas-upnp-org:device:MediaRenderer:1" in msg

    def test_parse_upnp_response_with_location(self):
        """Test parsing UPnP response with location header."""
        response = (
            "HTTP/1.1 200 OK\r\n"
            "LOCATION: http://192.168.1.100:80/description.xml\r\n"
            "SERVER: Cambridge Audio MXN10\r\n"
            "\r\n"
        )
        device = UPnPDiscovery._parse_upnp_response(response, "192.168.1.100")

        assert device is not None
        assert device.ip_address == "192.168.1.100"
        assert device.port == 80
        assert "Cambridge Audio" in device.name

    def test_parse_upnp_response_without_location(self):
        """Test parsing UPnP response without location header."""
        response = (
            "HTTP/1.1 200 OK\r\n"
            "SERVER: Some Device\r\n"
            "\r\n"
        )
        device = UPnPDiscovery._parse_upnp_response(response, "192.168.1.100")

        assert device is None

    def test_parse_upnp_response_cambridge_server(self):
        """Test parsing UPnP response with Cambridge Audio server."""
        response = (
            "HTTP/1.1 200 OK\r\n"
            "LOCATION: http://192.168.1.100:80/description.xml\r\n"
            "SERVER: Cambridge Audio MXN10/1.0\r\n"
            "\r\n"
        )
        device = UPnPDiscovery._parse_upnp_response(response, "192.168.1.100")

        assert device is not None
        assert "Cambridge Audio" in device.name

    def test_parse_upnp_response_generic_server(self):
        """Test parsing UPnP response with generic server."""
        response = (
            "HTTP/1.1 200 OK\r\n"
            "LOCATION: http://192.168.1.100:80/description.xml\r\n"
            "SERVER: Generic Media Server\r\n"
            "\r\n"
        )
        device = UPnPDiscovery._parse_upnp_response(response, "192.168.1.100")

        assert device is not None
        assert device.name == "Unknown Cambridge Audio Device"

    def test_parse_upnp_response_case_insensitive(self):
        """Test that header parsing is case insensitive."""
        response = (
            "HTTP/1.1 200 OK\r\n"
            "location: http://192.168.1.100:80/description.xml\r\n"
            "server: Cambridge Audio MXN10\r\n"
            "\r\n"
        )
        device = UPnPDiscovery._parse_upnp_response(response, "192.168.1.100")

        assert device is not None
        assert device.ip_address == "192.168.1.100"


class TestDiscoverDevices:
    """Tests for discover_devices function."""

    @pytest.mark.asyncio
    async def test_discover_devices_returns_list(self):
        """Test that discover_devices returns a list."""
        with patch.object(UPnPDiscovery, "discover", new_callable=AsyncMock) as mock:
            mock.return_value = []
            result = await discover_devices(timeout=1.0)
            assert isinstance(result, list)

    @pytest.mark.asyncio
    async def test_discover_devices_passes_timeout(self):
        """Test that discover_devices passes timeout parameter."""
        with patch.object(UPnPDiscovery, "discover", new_callable=AsyncMock) as mock:
            mock.return_value = []
            await discover_devices(timeout=3.0)
            mock.assert_called_once_with(3.0)

    @pytest.mark.asyncio
    async def test_discover_devices_returns_found_devices(self):
        """Test that discover_devices returns found devices."""
        device = DeviceInfo(
            ip_address="192.168.1.100",
            name="Cambridge Audio MXN10",
            discovery_method=DiscoveryMethod.UPNP,
        )
        with patch.object(UPnPDiscovery, "discover", new_callable=AsyncMock) as mock:
            mock.return_value = [device]
            result = await discover_devices()

            assert len(result) == 1
            assert result[0].ip_address == "192.168.1.100"
            assert result[0].discovery_method == DiscoveryMethod.UPNP


class TestVerifyDevice:
    """Tests for verify_device function."""

    @pytest.mark.asyncio
    async def test_verify_device_success(self):
        """Test verify_device with successful connection."""
        mock_info = MagicMock()
        mock_info.name = "Living Room"
        mock_info.model = "MXN10"
        mock_info.unit_id = "ABC123"
        mock_info.api_version = "2.0"

        with patch("cambridge_smoip.discovery.StreamMagicClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client.get_info = AsyncMock(return_value=mock_info)
            mock_client.connect = AsyncMock()
            mock_client.disconnect = AsyncMock()
            mock_client_class.return_value = mock_client

            result = await verify_device("192.168.1.100")

            assert result is not None
            assert result.ip_address == "192.168.1.100"
            assert result.name == "Living Room"
            assert result.model == "MXN10"
            assert result.discovery_method == DiscoveryMethod.DIRECT

    @pytest.mark.asyncio
    async def test_verify_device_connection_error(self):
        """Test verify_device with connection error."""
        from aiostreammagic import StreamMagicConnectionError

        with patch("cambridge_smoip.discovery.StreamMagicClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client.connect = AsyncMock(side_effect=StreamMagicConnectionError())
            mock_client_class.return_value = mock_client

            result = await verify_device("192.168.1.100")

            assert result is None

    @pytest.mark.asyncio
    async def test_verify_device_timeout(self):
        """Test verify_device with timeout."""
        with patch("cambridge_smoip.discovery.StreamMagicClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client.connect = AsyncMock(side_effect=asyncio.TimeoutError())
            mock_client_class.return_value = mock_client

            result = await verify_device("192.168.1.100")

            assert result is None

    @pytest.mark.asyncio
    async def test_verify_device_streammagic_error(self):
        """Test verify_device with StreamMagic error."""
        from aiostreammagic import StreamMagicError

        with patch("cambridge_smoip.discovery.StreamMagicClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client.connect = AsyncMock(side_effect=StreamMagicError())
            mock_client_class.return_value = mock_client

            result = await verify_device("192.168.1.100")

            assert result is None
