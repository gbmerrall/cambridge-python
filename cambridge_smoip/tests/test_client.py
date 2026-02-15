"""Tests for CambridgeSmoIPClient."""

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from cambridge_smoip.client import CambridgeSmoIPClient, create_client
from cambridge_smoip.models import DiscoveryMethod, PlaybackState


class TestCreateClient:
    """Tests for create_client factory function."""

    def test_create_client_default_port(self):
        """Test create_client with default port."""
        with patch("cambridge_smoip.client.StreamMagicClient"):
            client = create_client("192.168.1.100")
            assert client.host == "192.168.1.100"
            assert client.port == 80

    def test_create_client_custom_port(self):
        """Test create_client with custom port."""
        with patch("cambridge_smoip.client.StreamMagicClient"):
            client = create_client("192.168.1.100", port=8080)
            assert client.host == "192.168.1.100"
            assert client.port == 8080

    def test_create_client_returns_client_instance(self):
        """Test that create_client returns CambridgeSmoIPClient."""
        with patch("cambridge_smoip.client.StreamMagicClient"):
            client = create_client("192.168.1.100")
            assert isinstance(client, CambridgeSmoIPClient)


class TestCambridgeSmoIPClientInit:
    """Tests for CambridgeSmoIPClient initialization."""

    def test_init_stores_host_and_port(self):
        """Test that init stores host and port."""
        with patch("cambridge_smoip.client.StreamMagicClient"):
            client = CambridgeSmoIPClient("192.168.1.100", 8080)
            assert client.host == "192.168.1.100"
            assert client.port == 8080

    def test_init_creates_internal_client(self):
        """Test that init creates StreamMagicClient."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            CambridgeSmoIPClient("192.168.1.100")
            mock_class.assert_called_once_with("192.168.1.100")

    def test_init_empty_callbacks(self):
        """Test that init starts with empty callbacks."""
        with patch("cambridge_smoip.client.StreamMagicClient"):
            client = CambridgeSmoIPClient("192.168.1.100")
            assert client._callbacks == []
            assert client._subscribed is False


class TestCambridgeSmoIPClientConnection:
    """Tests for connection methods."""

    @pytest.mark.asyncio
    async def test_connect(self):
        """Test connect method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.connect()

            mock_internal.connect.assert_called_once()

    @pytest.mark.asyncio
    async def test_disconnect(self):
        """Test disconnect method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_internal.session = None
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.disconnect()

            mock_internal.disconnect.assert_called_once()

    @pytest.mark.asyncio
    async def test_context_manager(self):
        """Test async context manager."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_internal.session = None
            mock_class.return_value = mock_internal

            async with CambridgeSmoIPClient("192.168.1.100") as client:
                assert client is not None

            mock_internal.connect.assert_called_once()
            mock_internal.disconnect.assert_called_once()

    def test_is_connected(self):
        """Test is_connected property."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = MagicMock()
            mock_internal.is_connected.return_value = True
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            assert client.is_connected is True

            mock_internal.is_connected.return_value = False
            assert client.is_connected is False


class TestCambridgeSmoIPClientDeviceInfo:
    """Tests for device info methods."""

    @pytest.mark.asyncio
    async def test_get_device_info(self):
        """Test get_device_info method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_info = MagicMock()
            mock_info.name = "Living Room"
            mock_info.model = "MXN10"
            mock_info.unit_id = "ABC123"
            mock_info.api_version = "2.0"
            mock_internal.get_info = AsyncMock(return_value=mock_info)
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            device_info = await client.get_device_info()

            assert device_info.ip_address == "192.168.1.100"
            assert device_info.name == "Living Room"
            assert device_info.model == "MXN10"
            assert device_info.discovery_method == DiscoveryMethod.DIRECT

    @pytest.mark.asyncio
    async def test_get_sources(self):
        """Test get_sources method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_source = MagicMock(id="SRC1")
            mock_source.name = "Source 1"
            mock_internal.get_sources = AsyncMock(return_value=[mock_source])
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            sources = await client.get_sources()

            assert len(sources) == 1
            assert sources[0].id == "SRC1"

    @pytest.mark.asyncio
    async def test_get_presets(self):
        """Test get_presets method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_preset = MagicMock(preset_id=1)
            mock_preset.name = "Preset 1"
            mock_preset_list = MagicMock(presets=[mock_preset])
            mock_internal.get_preset_list = AsyncMock(return_value=mock_preset_list)
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            presets = await client.get_presets()

            assert len(presets) == 1
            assert presets[0].preset_id == 1


class TestCambridgeSmoIPClientPlaybackControls:
    """Tests for playback control methods."""

    @pytest.mark.asyncio
    async def test_play(self):
        """Test play method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.play()

            mock_internal.play.assert_called_once()

    @pytest.mark.asyncio
    async def test_pause(self):
        """Test pause method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.pause()

            mock_internal.pause.assert_called_once()

    @pytest.mark.asyncio
    async def test_stop(self):
        """Test stop method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.stop()

            mock_internal.stop.assert_called_once()

    @pytest.mark.asyncio
    async def test_play_pause(self):
        """Test play_pause method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.play_pause()

            mock_internal.play_pause.assert_called_once()

    @pytest.mark.asyncio
    async def test_next_track(self):
        """Test next_track method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.next_track()

            mock_internal.next_track.assert_called_once()

    @pytest.mark.asyncio
    async def test_previous_track(self):
        """Test previous_track method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.previous_track()

            mock_internal.previous_track.assert_called_once()

    @pytest.mark.asyncio
    async def test_seek(self):
        """Test seek method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.seek(120)

            mock_internal.media_seek.assert_called_once_with(120)


class TestCambridgeSmoIPClientVolumeControl:
    """Tests for volume control methods."""

    @pytest.mark.asyncio
    async def test_volume_up(self):
        """Test volume_up method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.volume_up()

            mock_internal.volume_up.assert_called_once()

    @pytest.mark.asyncio
    async def test_volume_down(self):
        """Test volume_down method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.volume_down()

            mock_internal.volume_down.assert_called_once()

    @pytest.mark.asyncio
    async def test_set_volume(self):
        """Test set_volume method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.set_volume(50)

            mock_internal.set_volume.assert_called_once_with(50)

    @pytest.mark.asyncio
    async def test_set_mute_true(self):
        """Test set_mute with True."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.set_mute(True)

            mock_internal.set_mute.assert_called_once_with(True)

    @pytest.mark.asyncio
    async def test_set_mute_false(self):
        """Test set_mute with False."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.set_mute(False)

            mock_internal.set_mute.assert_called_once_with(False)


class TestCambridgeSmoIPClientShuffleRepeat:
    """Tests for shuffle and repeat methods."""

    @pytest.mark.asyncio
    async def test_set_shuffle_true(self):
        """Test set_shuffle with True."""
        from aiostreammagic import ShuffleMode

        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.set_shuffle(True)

            mock_internal.set_shuffle.assert_called_once_with(ShuffleMode.ALL)

    @pytest.mark.asyncio
    async def test_set_shuffle_false(self):
        """Test set_shuffle with False."""
        from aiostreammagic import ShuffleMode

        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.set_shuffle(False)

            mock_internal.set_shuffle.assert_called_once_with(ShuffleMode.OFF)

    @pytest.mark.asyncio
    async def test_set_repeat_true(self):
        """Test set_repeat with True."""
        from aiostreammagic import RepeatMode

        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.set_repeat(True)

            mock_internal.set_repeat.assert_called_once_with(RepeatMode.ALL)

    @pytest.mark.asyncio
    async def test_set_repeat_false(self):
        """Test set_repeat with False."""
        from aiostreammagic import RepeatMode

        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.set_repeat(False)

            mock_internal.set_repeat.assert_called_once_with(RepeatMode.OFF)


class TestCambridgeSmoIPClientPowerControl:
    """Tests for power control methods."""

    @pytest.mark.asyncio
    async def test_power_on(self):
        """Test power_on method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.power_on()

            mock_internal.power_on.assert_called_once()

    @pytest.mark.asyncio
    async def test_power_off(self):
        """Test power_off method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.power_off()

            mock_internal.power_off.assert_called_once()


class TestCambridgeSmoIPClientSourceControl:
    """Tests for source control methods."""

    @pytest.mark.asyncio
    async def test_set_source(self):
        """Test set_source method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.set_source("MEDIA_PLAYER")

            mock_internal.set_source_by_id.assert_called_once_with("MEDIA_PLAYER")

    @pytest.mark.asyncio
    async def test_set_source_by_name_found(self):
        """Test set_source_by_name when source is found."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_source = MagicMock(id="MEDIA_PLAYER")
            mock_source.name = "Media Player"
            mock_internal.get_sources = AsyncMock(return_value=[mock_source])
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.set_source_by_name("Media Player")

            mock_internal.set_source_by_id.assert_called_once_with("MEDIA_PLAYER")

    @pytest.mark.asyncio
    async def test_set_source_by_name_not_found(self):
        """Test set_source_by_name when source is not found."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_source = MagicMock(id="MEDIA_PLAYER")
            mock_source.name = "Media Player"
            mock_internal.get_sources = AsyncMock(return_value=[mock_source])
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")

            with pytest.raises(ValueError) as exc_info:
                await client.set_source_by_name("Unknown Source")

            assert "Unknown Source" in str(exc_info.value)


class TestCambridgeSmoIPClientPresetControl:
    """Tests for preset control methods."""

    @pytest.mark.asyncio
    async def test_recall_preset(self):
        """Test recall_preset method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.recall_preset(1)

            mock_internal.recall_preset.assert_called_once_with(1)


class TestCambridgeSmoIPClientRadioControl:
    """Tests for radio control methods."""

    @pytest.mark.asyncio
    async def test_play_radio_url(self):
        """Test play_radio_url method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.play_radio_url("http://example.com/stream.mp3")

            mock_internal.play_radio_url.assert_called_once_with(
                "Radio", "http://example.com/stream.mp3"
            )

    @pytest.mark.asyncio
    async def test_play_radio_airable(self):
        """Test play_radio_airable method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")
            await client.play_radio_airable(12345)

            mock_internal.play_radio_airable.assert_called_once_with("Radio", 12345)


class TestCambridgeSmoIPClientCallbacks:
    """Tests for callback registration methods."""

    @pytest.mark.asyncio
    async def test_register_state_callback(self):
        """Test register_state_callback method."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")

            async def callback(state):
                pass

            await client.register_state_callback(callback)

            assert callback in client._callbacks
            assert client._subscribed is True
            mock_internal.register_state_update_callbacks.assert_called_once()

    @pytest.mark.asyncio
    async def test_register_multiple_callbacks(self):
        """Test registering multiple callbacks."""
        with patch("cambridge_smoip.client.StreamMagicClient") as mock_class:
            mock_internal = AsyncMock()
            mock_class.return_value = mock_internal

            client = CambridgeSmoIPClient("192.168.1.100")

            async def callback1(state):
                pass

            async def callback2(state):
                pass

            await client.register_state_callback(callback1)
            await client.register_state_callback(callback2)

            assert len(client._callbacks) == 2
            # Should only register with internal client once
            mock_internal.register_state_update_callbacks.assert_called_once()

    def test_unregister_state_callback(self):
        """Test unregister_state_callback method."""
        with patch("cambridge_smoip.client.StreamMagicClient"):
            client = CambridgeSmoIPClient("192.168.1.100")

            async def callback(state):
                pass

            client._callbacks.append(callback)
            client.unregister_state_callback(callback)

            assert callback not in client._callbacks

    def test_unregister_nonexistent_callback(self):
        """Test unregistering a callback that was not registered."""
        with patch("cambridge_smoip.client.StreamMagicClient"):
            client = CambridgeSmoIPClient("192.168.1.100")

            async def callback(state):
                pass

            # Should not raise an error
            client.unregister_state_callback(callback)
            assert client._callbacks == []
