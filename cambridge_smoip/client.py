"""Client for Cambridge Audio devices."""

import asyncio
from typing import Optional, List, AsyncIterator, Callable, Awaitable

from aiostreammagic import (
    StreamMagicClient,
    RepeatMode as AiostreammagicRepeatMode,
    ShuffleMode as AiostreammagicShuffleMode,
    TransportControl,
)
from aiostreammagic.models import CallbackType, Source, Preset

from .models import PlaybackStateInfo, PlaybackState


class CambridgeSmoIPClient:
    """Enhanced client for Cambridge Audio devices.

    This class wraps aiostreammagic.StreamMagicClient with additional
    convenience methods and simplified APIs.
    """

    def __init__(self, host: str, port: int = 80):
        """Initialize client.

        Args:
            host: Device IP address or hostname
            port: Device port (default: 80)
        """
        self.host = host
        self.port = port
        self._client = StreamMagicClient(host)
        self._callbacks: List[Callable[[PlaybackStateInfo], Awaitable[None]]] = []
        self._subscribed = False

    async def __aenter__(self):
        """Async context manager entry."""
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.disconnect()
        return False

    async def connect(self, timeout: float = 5.0) -> None:
        """Connect to the device.

        Args:
            timeout: Connection timeout in seconds
        """
        await self._client.connect()

    async def disconnect(self) -> None:
        """Disconnect from the device."""
        await self._client.disconnect()
        # Give aiohttp session time to clean up
        if hasattr(self._client, 'session') and self._client.session and not self._client.session.closed:
            await asyncio.sleep(0.01)
            await self._client.session.close()
    @property
    def is_connected(self) -> bool:
        """Check if connected to device."""
        return self._client.is_connected()

    # Device Information

    async def get_device_info(self):
        """Get device information.

        Returns:
            DeviceInfo with device details
        """
        from .models import DeviceInfo

        info = await self._client.get_info()
        return DeviceInfo.from_info(self.host, info)

    async def get_sources(self) -> List[Source]:
        """Get available input sources.

        Returns:
            List of Source objects
        """
        return await self._client.get_sources()

    async def get_presets(self) -> List[Preset]:
        """Get available presets.

        Returns:
            List of Preset objects
        """
        preset_list = await self._client.get_preset_list()
        return preset_list.presets

    # Playback State

    async def get_playback_state(self) -> PlaybackStateInfo:
        """Get current playback state.

        Returns:
            PlaybackStateInfo with complete state
        """
        await self._client.get_state()
        await self._client.get_now_playing()
        await self._client.get_play_state()
        return PlaybackStateInfo.from_client(self._client)

    # Playback Controls

    async def play(self) -> None:
        """Start playback."""
        await self._client.play()

    async def pause(self) -> None:
        """Pause playback."""
        await self._client.pause()

    async def stop(self) -> None:
        """Stop playback."""
        await self._client.stop()

    async def play_pause(self) -> None:
        """Toggle play/pause."""
        await self._client.play_pause()

    async def next_track(self) -> None:
        """Skip to next track."""
        await self._client.next_track()

    async def previous_track(self) -> None:
        """Skip to previous track."""
        await self._client.previous_track()

    async def seek(self, position: int) -> None:
        """Seek to position in current track.

        Args:
            position: Position in seconds
        """
        await self._client.media_seek(position)

    # Volume Control

    async def volume_up(self) -> None:
        """Increase volume by one step."""
        await self._client.volume_up()

    async def volume_down(self) -> None:
        """Decrease volume by one step."""
        await self._client.volume_down()

    async def set_volume(self, volume: int) -> None:
        """Set volume level.

        Args:
            volume: Volume level (0-100)
        """
        await self._client.set_volume(volume)

    async def set_mute(self, mute: bool) -> None:
        """Set mute state.

        Args:
            mute: True to mute, False to unmute
        """
        await self._client.set_mute(mute)

    # Shuffle and Repeat

    async def set_shuffle(self, shuffle: bool) -> None:
        """Set shuffle mode.

        Args:
            shuffle: True to enable shuffle, False to disable
        """
        mode = AiostreammagicShuffleMode.ALL if shuffle else AiostreammagicShuffleMode.OFF
        await self._client.set_shuffle(mode)

    async def set_repeat(self, repeat: bool) -> None:
        """Set repeat mode.

        Args:
            repeat: True to enable repeat, False to disable
        """
        mode = AiostreammagicRepeatMode.ALL if repeat else AiostreammagicRepeatMode.OFF
        await self._client.set_repeat(mode)

    # Power Control

    async def power_on(self) -> None:
        """Power on the device."""
        await self._client.power_on()

    async def power_off(self) -> None:
        """Power off the device."""
        await self._client.power_off()

    # Source Control

    async def set_source(self, source_id: str) -> None:
        """Set input source by ID.

        Args:
            source_id: Source ID
        """
        await self._client.set_source_by_id(source_id)

    async def set_source_by_name(self, name: str) -> None:
        """Set input source by name.

        Args:
            name: Source name

        Raises:
            ValueError: If source not found
        """
        sources = await self.get_sources()
        for source in sources:
            if source.name == name:
                await self._client.set_source_by_id(source.id)
                return
        raise ValueError(f"Source '{name}' not found")

    # Preset Control

    async def recall_preset(self, preset_id: int) -> None:
        """Recall a preset.

        Args:
            preset_id: Preset ID
        """
        await self._client.recall_preset(preset_id)

    # Radio Playback

    async def play_radio_url(self, url: str) -> None:
        """Play radio stream by URL.

        Args:
            url: Radio stream URL
        """
        await self._client.play_radio_url("Radio", url)

    async def play_radio_airable(self, radio_id: int) -> None:
        """Play radio from Airable.

        Args:
            radio_id: Airable radio ID
        """
        await self._client.play_radio_airable("Radio", radio_id)

    # Real-time Updates

    async def register_state_callback(
        self, callback: Callable[[PlaybackStateInfo], Awaitable[None]]
    ) -> None:
        """Register a callback for state updates.

        Args:
            callback: Async callback function that receives PlaybackStateInfo
        """
        self._callbacks.append(callback)
        if not self._subscribed:
            await self._client.register_state_update_callbacks(self._on_state_update)
            self._subscribed = True

    def unregister_state_callback(
        self, callback: Callable[[PlaybackStateInfo], Awaitable[None]]
    ) -> None:
        """Unregister a state update callback.

        Args:
            callback: The callback to remove
        """
        if callback in self._callbacks:
            self._callbacks.remove(callback)

    async def _on_state_update(self, _client, _callback_type: CallbackType) -> None:
        """Internal callback handler."""
        state = PlaybackStateInfo.from_client(self._client)

        # Call all registered callbacks
        for callback in self._callbacks:
            try:
                await callback(state)
            except Exception:
                pass

    async def stream_updates(self) -> AsyncIterator[PlaybackStateInfo]:
        """Stream playback state updates.

        Yields:
            PlaybackStateInfo updates as they arrive

        Example:
            async for state in client.stream_updates():
                print(f"Playing: {state.track.title}")
        """
        queue: asyncio.Queue[PlaybackStateInfo] = asyncio.Queue()

        async def callback(state: PlaybackStateInfo) -> None:
            await queue.put(state)

        await self.register_state_callback(callback)

        try:
            while self.is_connected:
                yield await queue.get()
        finally:
            self.unregister_state_callback(callback)


def create_client(host: str, port: int = 80) -> CambridgeSmoIPClient:
    """Create a client for a specific device.

    Args:
        host: Device IP address or hostname
        port: Device port (default: 80)

    Returns:
        Configured CambridgeSmoIPClient
    """
    return CambridgeSmoIPClient(host, port)
