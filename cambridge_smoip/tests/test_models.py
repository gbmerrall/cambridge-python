"""Tests for data models."""

from datetime import datetime
from unittest.mock import MagicMock

import pytest

from cambridge_smoip.models import (
    DeviceInfo,
    DiscoveryMethod,
    PlaybackState,
    PlaybackStateInfo,
    TrackInfo,
)


class TestPlaybackState:
    """Tests for PlaybackState enum."""

    def test_playback_state_values(self):
        """Test that all expected playback states exist."""
        assert PlaybackState.UNKNOWN.value == "unknown"
        assert PlaybackState.PLAYING.value == "playing"
        assert PlaybackState.PAUSED.value == "paused"
        assert PlaybackState.STOPPED.value == "stopped"
        assert PlaybackState.BUFFERING.value == "buffering"
        assert PlaybackState.IDLE.value == "idle"
        assert PlaybackState.OFF.value == "off"

    def test_playback_state_from_value(self):
        """Test creating PlaybackState from string value."""
        assert PlaybackState("playing") == PlaybackState.PLAYING
        assert PlaybackState("paused") == PlaybackState.PAUSED


class TestDiscoveryMethod:
    """Tests for DiscoveryMethod enum."""

    def test_discovery_method_values(self):
        """Test that all expected discovery methods exist."""
        assert DiscoveryMethod.UNKNOWN.value == "unknown"
        assert DiscoveryMethod.UPNP.value == "upnp"
        assert DiscoveryMethod.DIRECT.value == "direct"


class TestTrackInfo:
    """Tests for TrackInfo dataclass."""

    def test_track_info_defaults(self):
        """Test TrackInfo with default values."""
        track = TrackInfo()
        assert track.title is None
        assert track.artist is None
        assert track.album is None
        assert track.album_art_url is None
        assert track.duration is None
        assert track.position is None

    def test_track_info_with_values(self):
        """Test TrackInfo with provided values."""
        track = TrackInfo(
            title="Test Song",
            artist="Test Artist",
            album="Test Album",
            duration=180,
            position=60,
            sample_rate=44100,
            bitrate=320,
            codec="FLAC",
            lossless=True,
        )
        assert track.title == "Test Song"
        assert track.artist == "Test Artist"
        assert track.album == "Test Album"
        assert track.duration == 180
        assert track.position == 60
        assert track.sample_rate == 44100
        assert track.bitrate == 320
        assert track.codec == "FLAC"
        assert track.lossless is True

    def test_track_info_to_dict(self):
        """Test TrackInfo.to_dict() method."""
        track = TrackInfo(
            title="Test Song",
            artist="Test Artist",
            album="Test Album",
            duration=180,
            position=60,
        )
        result = track.to_dict()

        assert isinstance(result, dict)
        assert result["title"] == "Test Song"
        assert result["artist"] == "Test Artist"
        assert result["album"] == "Test Album"
        assert result["duration"] == 180
        assert result["position"] == 60
        assert result["album_art_url"] is None

    def test_track_info_to_dict_all_fields(self):
        """Test that to_dict includes all expected fields."""
        track = TrackInfo()
        result = track.to_dict()

        expected_keys = [
            "title",
            "artist",
            "album",
            "album_art_url",
            "track_number",
            "duration",
            "position",
            "station",
            "radio_id",
            "sample_rate",
            "bitrate",
            "codec",
            "lossless",
            "sample_format",
            "mqa",
            "signal",
            "source",
        ]
        for key in expected_keys:
            assert key in result

    def test_track_info_from_metadata(self):
        """Test TrackInfo.from_metadata() class method."""
        mock_metadata = MagicMock()
        mock_metadata.title = "Test Title"
        mock_metadata.artist = "Test Artist"
        mock_metadata.album = "Test Album"
        mock_metadata.art_url = "http://example.com/art.jpg"
        mock_metadata.duration = 240
        mock_metadata.station = "Radio Station"
        mock_metadata.radio_id = 123
        mock_metadata.sample_rate = 96000
        mock_metadata.bitrate = 1411
        mock_metadata.codec = "FLAC"
        mock_metadata.lossless = True
        mock_metadata.sample_format = "24/96"
        mock_metadata.mqa = None
        mock_metadata.signal = True
        mock_metadata.source = "Tidal"

        track = TrackInfo.from_metadata(mock_metadata, position=120)

        assert track.title == "Test Title"
        assert track.artist == "Test Artist"
        assert track.album == "Test Album"
        assert track.album_art_url == "http://example.com/art.jpg"
        assert track.duration == 240
        assert track.position == 120
        assert track.station == "Radio Station"
        assert track.sample_rate == 96000
        assert track.codec == "FLAC"
        assert track.lossless is True


class TestDeviceInfo:
    """Tests for DeviceInfo dataclass."""

    def test_device_info_defaults(self):
        """Test DeviceInfo with minimal values."""
        device = DeviceInfo(ip_address="192.168.1.100")
        assert device.ip_address == "192.168.1.100"
        assert device.port == 80
        assert device.name is None
        assert device.model is None
        assert device.manufacturer == "Cambridge Audio"
        assert device.discovery_method == DiscoveryMethod.UNKNOWN

    def test_device_info_with_values(self):
        """Test DeviceInfo with all values."""
        device = DeviceInfo(
            ip_address="192.168.1.100",
            port=8080,
            name="Living Room",
            model="MXN10",
            manufacturer="Cambridge Audio",
            unit_id="ABC123",
            api_version="1.0",
            discovery_method=DiscoveryMethod.UPNP,
        )
        assert device.ip_address == "192.168.1.100"
        assert device.port == 8080
        assert device.name == "Living Room"
        assert device.model == "MXN10"
        assert device.unit_id == "ABC123"
        assert device.api_version == "1.0"
        assert device.discovery_method == DiscoveryMethod.UPNP

    def test_device_info_http_url(self):
        """Test DeviceInfo.http_url property."""
        device = DeviceInfo(ip_address="192.168.1.100", port=80)
        assert device.http_url == "http://192.168.1.100:80"

        device2 = DeviceInfo(ip_address="192.168.1.100", port=8080)
        assert device2.http_url == "http://192.168.1.100:8080"

    def test_device_info_from_info(self):
        """Test DeviceInfo.from_info() class method."""
        mock_info = MagicMock()
        mock_info.name = "Living Room"
        mock_info.model = "MXN10"
        mock_info.unit_id = "ABC123"
        mock_info.api_version = "2.0"

        device = DeviceInfo.from_info("192.168.1.100", mock_info)

        assert device.ip_address == "192.168.1.100"
        assert device.name == "Living Room"
        assert device.model == "MXN10"
        assert device.unit_id == "ABC123"
        assert device.api_version == "2.0"
        assert device.discovery_method == DiscoveryMethod.DIRECT


class TestPlaybackStateInfo:
    """Tests for PlaybackStateInfo dataclass."""

    def test_playback_state_info_defaults(self):
        """Test PlaybackStateInfo with minimal values."""
        state = PlaybackStateInfo(state=PlaybackState.IDLE)
        assert state.state == PlaybackState.IDLE
        assert state.track is None
        assert state.power is False
        assert state.source is None
        assert state.volume_percent is None
        assert state.mute is False
        assert state.shuffle is False
        assert state.repeat is False
        assert state.controls == []

    def test_playback_state_info_with_values(self):
        """Test PlaybackStateInfo with all values."""
        track = TrackInfo(title="Test Song", artist="Test Artist")
        state = PlaybackStateInfo(
            state=PlaybackState.PLAYING,
            track=track,
            power=True,
            source="MEDIA_PLAYER",
            source_name="Media Player",
            volume_percent=50,
            volume_db=-30,
            mute=False,
            shuffle=True,
            repeat=True,
        )
        assert state.state == PlaybackState.PLAYING
        assert state.track.title == "Test Song"
        assert state.power is True
        assert state.source == "MEDIA_PLAYER"
        assert state.source_name == "Media Player"
        assert state.volume_percent == 50
        assert state.volume_db == -30
        assert state.shuffle is True
        assert state.repeat is True

    def test_playback_state_info_to_dict(self):
        """Test PlaybackStateInfo.to_dict() method."""
        state = PlaybackStateInfo(
            state=PlaybackState.PLAYING,
            power=True,
            source="MEDIA_PLAYER",
            source_name="Media Player",
            volume_percent=50,
            mute=False,
            shuffle=True,
            repeat=False,
        )
        result = state.to_dict()

        assert isinstance(result, dict)
        assert result["state"] == "playing"
        assert result["power"] is True
        assert result["source"] == "MEDIA_PLAYER"
        assert result["source_name"] == "Media Player"
        assert result["volume_percent"] == 50
        assert result["mute"] is False
        assert result["shuffle"] is True
        assert result["repeat"] is False
        assert "track" not in result  # No track set

    def test_playback_state_info_to_dict_with_track(self):
        """Test PlaybackStateInfo.to_dict() with track info."""
        track = TrackInfo(title="Test Song", artist="Test Artist")
        state = PlaybackStateInfo(
            state=PlaybackState.PLAYING,
            track=track,
        )
        result = state.to_dict()

        assert "track" in result
        assert result["track"]["title"] == "Test Song"
        assert result["track"]["artist"] == "Test Artist"

    def test_playback_state_info_from_client_playing(self):
        """Test PlaybackStateInfo.from_client() with playing state."""
        mock_client = _create_mock_client("play")

        state = PlaybackStateInfo.from_client(mock_client)

        assert state.state == PlaybackState.PLAYING
        assert state.power is True
        assert state.volume_percent == 50

    def test_playback_state_info_from_client_paused(self):
        """Test PlaybackStateInfo.from_client() with paused state."""
        mock_client = _create_mock_client("pause")

        state = PlaybackStateInfo.from_client(mock_client)

        assert state.state == PlaybackState.PAUSED

    def test_playback_state_info_from_client_buffering(self):
        """Test PlaybackStateInfo.from_client() with connecting state."""
        mock_client = _create_mock_client("connecting")

        state = PlaybackStateInfo.from_client(mock_client)

        assert state.state == PlaybackState.BUFFERING

    def test_playback_state_info_from_client_idle(self):
        """Test PlaybackStateInfo.from_client() with stop state."""
        mock_client = _create_mock_client("stop")

        state = PlaybackStateInfo.from_client(mock_client)

        assert state.state == PlaybackState.IDLE

    def test_playback_state_info_from_client_ready(self):
        """Test PlaybackStateInfo.from_client() with ready state."""
        mock_client = _create_mock_client("ready")

        state = PlaybackStateInfo.from_client(mock_client)

        assert state.state == PlaybackState.IDLE

    def test_playback_state_info_from_client_unknown(self):
        """Test PlaybackStateInfo.from_client() with unknown state."""
        mock_client = _create_mock_client("some_unknown_state")

        state = PlaybackStateInfo.from_client(mock_client)

        assert state.state == PlaybackState.UNKNOWN


def _create_mock_client(play_state: str) -> MagicMock:
    """Create a mock StreamMagicClient for testing."""
    from aiostreammagic import RepeatMode, ShuffleMode

    mock_client = MagicMock()

    # Mock play_state
    mock_client.play_state.state = play_state
    mock_client.play_state.position = 60
    mock_client.play_state.metadata = None
    mock_client.play_state.mode_shuffle = ShuffleMode.OFF
    mock_client.play_state.mode_repeat = RepeatMode.OFF

    # Mock state
    mock_client.state.power = True
    mock_client.state.source = "MEDIA_PLAYER"
    mock_client.state.volume_percent = 50
    mock_client.state.volume_db = -30
    mock_client.state.mute = False

    # Mock sources
    mock_source = MagicMock()
    mock_source.id = "MEDIA_PLAYER"
    mock_source.name = "Media Player"
    mock_client.sources = [mock_source]

    # Mock now_playing
    mock_client.now_playing = None

    # Mock position_last_updated
    mock_client.position_last_updated = None

    return mock_client
