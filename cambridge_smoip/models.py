"""Data models for Cambridge Audio SMoIP."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict, Any

from aiostreammagic import (
    RepeatMode as AiostreammagicRepeatMode,
    ShuffleMode as AiostreammagicShuffleMode,
    TransportControl,
)
from aiostreammagic.models import (
    State,
    PlayState,
    NowPlaying,
    Info,
    PlayStateMetadata,
)


class PlaybackState(Enum):
    """Playback state enumeration."""
    UNKNOWN = "unknown"
    PLAYING = "playing"
    PAUSED = "paused"
    STOPPED = "stopped"
    BUFFERING = "buffering"
    IDLE = "idle"
    OFF = "off"


class DiscoveryMethod(Enum):
    """Method of device discovery."""
    UNKNOWN = "unknown"
    UPNP = "upnp"
    DIRECT = "direct"


@dataclass
class TrackInfo:
    """Enhanced track metadata structure."""

    # Basic track info
    title: Optional[str] = None
    artist: Optional[str] = None
    album: Optional[str] = None
    album_art_url: Optional[str] = None

    # Additional metadata
    track_number: Optional[int] = None
    duration: Optional[int] = None
    position: Optional[int] = None

    # Radio/streaming info
    station: Optional[str] = None
    radio_id: Optional[int] = None

    # Audio quality info
    sample_rate: Optional[int] = None
    bitrate: Optional[int] = None
    codec: Optional[str] = None
    lossless: Optional[bool] = None
    sample_format: Optional[str] = None
    mqa: Optional[str] = None
    signal: Optional[bool] = None

    # Source info
    source: Optional[str] = None

    # Timestamps
    position_updated_at: Optional[datetime] = None

    @classmethod
    def from_metadata(cls, metadata: PlayStateMetadata, position: int = None) -> "TrackInfo":
        """Create TrackInfo from aiostreammagic metadata."""
        return cls(
            title=metadata.title,
            artist=metadata.artist,
            album=metadata.album,
            album_art_url=metadata.art_url,
            duration=metadata.duration,
            position=position,
            station=metadata.station,
            radio_id=metadata.radio_id,
            sample_rate=metadata.sample_rate,
            bitrate=metadata.bitrate,
            codec=metadata.codec,
            lossless=metadata.lossless,
            sample_format=metadata.sample_format,
            mqa=metadata.mqa,
            signal=metadata.signal,
            source=metadata.source,
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "title": self.title,
            "artist": self.artist,
            "album": self.album,
            "album_art_url": self.album_art_url,
            "track_number": self.track_number,
            "duration": self.duration,
            "position": self.position,
            "station": self.station,
            "radio_id": self.radio_id,
            "sample_rate": self.sample_rate,
            "bitrate": self.bitrate,
            "codec": self.codec,
            "lossless": self.lossless,
            "sample_format": self.sample_format,
            "mqa": self.mqa,
            "signal": self.signal,
            "source": self.source,
        }


@dataclass
class DeviceInfo:
    """Information about a discovered Cambridge Audio device."""
    ip_address: str
    port: int = 80
    name: Optional[str] = None
    model: Optional[str] = None
    manufacturer: str = "Cambridge Audio"
    unit_id: Optional[str] = None
    api_version: Optional[str] = None
    discovery_method: DiscoveryMethod = DiscoveryMethod.UNKNOWN

    @classmethod
    def from_info(cls, ip_address: str, info: Info) -> "DeviceInfo":
        """Create DeviceInfo from aiostreammagic Info."""
        return cls(
            ip_address=ip_address,
            name=info.name,
            model=info.model,
            unit_id=info.unit_id,
            api_version=info.api_version,
            discovery_method=DiscoveryMethod.DIRECT,
        )

    @property
    def http_url(self) -> str:
        """Get the HTTP base URL."""
        return f"http://{self.ip_address}:{self.port}"


@dataclass
class PlaybackStateInfo:
    """Complete playback state information."""
    state: PlaybackState
    track: Optional[TrackInfo] = None
    power: bool = False
    source: Optional[str] = None
    source_name: Optional[str] = None
    volume_percent: Optional[int] = None
    volume_db: Optional[int] = None
    mute: bool = False
    shuffle: bool = False
    repeat: bool = False
    controls: List[TransportControl] = field(default_factory=list)

    @classmethod
    def from_client(cls, client) -> "PlaybackStateInfo":
        """Create PlaybackStateInfo from StreamMagicClient."""
        # Determine playback state
        play_state = client.play_state.state
        if play_state == "play":
            state = PlaybackState.PLAYING
        elif play_state == "pause":
            state = PlaybackState.PAUSED
        elif play_state == "connecting":
            state = PlaybackState.BUFFERING
        elif play_state in ("stop", "ready"):
            state = PlaybackState.IDLE
        elif play_state == "NETWORK":
            state = PlaybackState.OFF
        else:
            state = PlaybackState.UNKNOWN

        # Get track info from play_state.metadata
        track = None
        if client.play_state.metadata:
            track = TrackInfo.from_metadata(
                client.play_state.metadata,
                position=client.play_state.position,
            )
            track.position_updated_at = client.position_last_updated

        # Get source name
        source_name = None
        if client.state.source:
            for src in client.sources:
                if src.id == client.state.source:
                    source_name = src.name
                    break

        # Determine shuffle state
        shuffle = client.play_state.mode_shuffle != AiostreammagicShuffleMode.OFF

        # Determine repeat state
        repeat = client.play_state.mode_repeat != AiostreammagicRepeatMode.OFF

        # Get available controls
        controls = client.now_playing.controls if client.now_playing else []

        return cls(
            state=state,
            track=track,
            power=client.state.power,
            source=client.state.source,
            source_name=source_name,
            volume_percent=client.state.volume_percent,
            volume_db=client.state.volume_db,
            mute=client.state.mute,
            shuffle=shuffle,
            repeat=repeat,
            controls=controls,
        )

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        result = {
            "state": self.state.value,
            "power": self.power,
            "source": self.source,
            "source_name": self.source_name,
            "volume_percent": self.volume_percent,
            "volume_db": self.volume_db,
            "mute": self.mute,
            "shuffle": self.shuffle,
            "repeat": self.repeat,
            "controls": [c.value for c in self.controls],
        }

        if self.track:
            result["track"] = self.track.to_dict()

        return result
