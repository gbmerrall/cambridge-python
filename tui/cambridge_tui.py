#!/usr/bin/env python3
"""Cambridge Audio Streamer TUI.

A terminal user interface for controlling Cambridge Audio network streamers.
Displays now playing information with album art and provides basic playback controls.

Usage:
    python cambridge_tui.py [IP_ADDRESS]
    python cambridge_tui.py --discover
"""

# Pre-set cell size BEFORE importing textual_image widgets to avoid terminal query
# that causes TimeoutError on some terminals
from textual_image._terminal import CellSize, get_cell_size

setattr(get_cell_size, "_result", CellSize(10, 20))

import argparse  # noqa: E402
import asyncio  # noqa: E402
import io  # noqa: E402
import sys  # noqa: E402
from typing import Optional  # noqa: E402

import httpx  # noqa: E402
from PIL import Image as PILImage  # noqa: E402
from textual import work  # noqa: E402
from textual.app import App, ComposeResult  # noqa: E402
from textual.containers import Container, Horizontal  # noqa: E402
from textual.reactive import reactive  # noqa: E402
from textual.widgets import Button, Footer, Header, Label, ProgressBar, Static  # noqa: E402
from textual.worker import get_current_worker  # noqa: E402
from textual_image.widget import Image as ImageWidget  # noqa: E402

from cambridge_smoip import create_client, discover_devices, PlaybackState  # noqa: E402


class AlbumArt(Static):
    """Widget to display album art."""

    DEFAULT_CSS = """
    AlbumArt {
        width: 20;
        height: 10;
        overflow: hidden;
    }

    AlbumArt .no-art {
        width: 100%;
        height: 100%;
        content-align: center middle;
        text-align: center;
        color: $text-muted;
    }
    """

    # Target size in terminal cells (width x height)
    ART_WIDTH = 20
    ART_HEIGHT = 10

    art_url: reactive[Optional[str]] = reactive(None, init=False)
    _current_url: Optional[str] = None

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Label("[No Album Art]", classes="no-art", id="no-art-label")

    def watch_art_url(self, url: Optional[str]) -> None:
        """Called when art_url changes."""
        try:
            if url != self._current_url:
                self._current_url = url
                if url:
                    self.fetch_art(url)
                else:
                    self._show_no_art()
        except Exception:
            pass

    @work(exclusive=True)
    async def fetch_art(self, url: str) -> None:
        """Fetch album art from URL."""
        worker = get_current_worker()
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(url, timeout=10.0)
                if worker.is_cancelled:
                    return
                if response.status_code == 200:
                    image_data = io.BytesIO(response.content)
                    pil_image = PILImage.open(image_data)
                    self._update_image(pil_image)
                else:
                    self._show_no_art()
        except Exception:
            self._show_no_art()

    def _update_image(self, pil_image: PILImage.Image) -> None:
        """Update the displayed image."""
        no_art = self.query_one("#no-art-label", Label)
        no_art.display = False

        existing = self.query("ImageWidget")
        for widget in existing:
            widget.remove()

        # Resize image to fit container (cell_width=10, cell_height=20 from VT340 defaults)
        target_width = self.ART_WIDTH * 10
        target_height = self.ART_HEIGHT * 20
        pil_image.thumbnail((target_width, target_height), PILImage.Resampling.LANCZOS)

        img_widget = ImageWidget(pil_image)
        self.mount(img_widget)

    def _show_no_art(self) -> None:
        """Show the no art label."""
        no_art = self.query_one("#no-art-label", Label)
        no_art.display = True

        existing = self.query("ImageWidget")
        for widget in existing:
            widget.remove()


class TrackInfoPanel(Static):
    """Widget to display track information."""

    DEFAULT_CSS = """
    TrackInfoPanel {
        width: 1fr;
        height: auto;
        padding: 1 2 1 24;
    }

    TrackInfoPanel .track-title {
        text-style: bold;
        color: $text;
        width: 100%;
    }

    TrackInfoPanel .track-artist {
        color: $primary;
        width: 100%;
    }

    TrackInfoPanel .track-album {
        color: $text-muted;
        width: 100%;
    }

    TrackInfoPanel .track-source {
        color: $secondary;
        margin-top: 1;
        width: 100%;
    }

    TrackInfoPanel .track-quality {
        color: $text-muted;
        width: 100%;
    }
    """

    title: reactive[str] = reactive("Not Playing", init=False)
    artist: reactive[str] = reactive("", init=False)
    album: reactive[str] = reactive("", init=False)
    source: reactive[str] = reactive("", init=False)
    quality: reactive[str] = reactive("", init=False)

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Label("Not Playing", classes="track-title", id="title")
        yield Label("", classes="track-artist", id="artist")
        yield Label("", classes="track-album", id="album")
        yield Label("", classes="track-source", id="source")
        yield Label("", classes="track-quality", id="quality")

    def watch_title(self, value: str) -> None:
        """Update title label."""
        self.query_one("#title", Label).update(value or "Not Playing")

    def watch_artist(self, value: str) -> None:
        """Update artist label."""
        self.query_one("#artist", Label).update(value or "")

    def watch_album(self, value: str) -> None:
        """Update album label."""
        self.query_one("#album", Label).update(value or "")

    def watch_source(self, value: str) -> None:
        """Update source label."""
        self.query_one("#source", Label).update(value or "")

    def watch_quality(self, value: str) -> None:
        """Update quality label."""
        self.query_one("#quality", Label).update(value or "")


class PlaybackProgress(Static):
    """Widget to display playback progress."""

    DEFAULT_CSS = """
    PlaybackProgress {
        width: 100%;
        height: 3;
        padding: 0 2;
    }

    PlaybackProgress Horizontal {
        width: 100%;
        height: 1;
    }

    PlaybackProgress .time {
        width: auto;
        min-width: 6;
    }

    PlaybackProgress ProgressBar {
        width: 1fr;
        margin: 0 1;
    }
    """

    position: reactive[int] = reactive(0, init=False)
    duration: reactive[int] = reactive(0, init=False)

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        with Horizontal():
            yield Label("0:00", classes="time", id="position")
            yield ProgressBar(
                total=100, show_eta=False, show_percentage=False, id="progress"
            )
            yield Label("0:00", classes="time", id="duration")

    def _format_time(self, seconds: int) -> str:
        """Format seconds as MM:SS."""
        if seconds is None or seconds < 0:
            return "0:00"
        minutes = seconds // 60
        secs = seconds % 60
        return f"{minutes}:{secs:02d}"

    def watch_position(self, value: int) -> None:
        """Update position display."""
        try:
            self.query_one("#position", Label).update(self._format_time(value))
            self._update_progress()
        except Exception:
            pass

    def watch_duration(self, value: int) -> None:
        """Update duration display."""
        try:
            self.query_one("#duration", Label).update(self._format_time(value))
            self._update_progress()
        except Exception:
            pass

    def _update_progress(self) -> None:
        """Update progress bar."""
        try:
            progress_bar = self.query_one("#progress", ProgressBar)
            if self.duration > 0:
                percent = (self.position / self.duration) * 100
                progress_bar.update(progress=percent)
            else:
                progress_bar.update(progress=0)
        except Exception:
            pass


class PlaybackControls(Static):
    """Widget for playback control buttons."""

    DEFAULT_CSS = """
    PlaybackControls {
        width: 100%;
        height: 3;
        align: center middle;
        padding: 0 2;
    }

    PlaybackControls Horizontal {
        align: center middle;
        width: auto;
    }

    PlaybackControls Button {
        min-width: 10;
        margin: 0 1;
    }

    PlaybackControls #play-pause {
        min-width: 12;
    }
    """

    is_playing: reactive[bool] = reactive(False, init=False)

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        with Horizontal():
            yield Button("|<", id="prev", variant="default")
            yield Button("Play", id="play-pause", variant="primary")
            yield Button(">|", id="next", variant="default")

    def watch_is_playing(self, value: bool) -> None:
        """Update play/pause button text."""
        try:
            btn = self.query_one("#play-pause", Button)
            btn.label = "Pause" if value else "Play"
        except Exception:
            pass


class StatusBar(Static):
    """Widget to display connection status."""

    DEFAULT_CSS = """
    StatusBar {
        width: 100%;
        height: 1;
        background: $surface;
        padding: 0 2;
    }

    StatusBar .status-text {
        width: 100%;
    }
    """

    status: reactive[str] = reactive("Disconnected", init=False)

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Label("Disconnected", classes="status-text", id="status")

    def watch_status(self, value: str) -> None:
        """Update status label."""
        try:
            self.query_one("#status", Label).update(value)
        except Exception:
            pass


class CambridgeTUI(App):
    """Cambridge Audio Streamer TUI Application."""

    CSS = """
    Screen {
        background: $surface-darken-1;
    }

    #main-container {
        width: 100%;
        height: 100%;
    }

    #now-playing {
        width: 100%;
        height: auto;
        padding: 1;
    }

    #now-playing-content {
        width: 100%;
        height: 12;
        layout: grid;
        grid-size: 2 1;
        grid-columns: 22 1fr;
    }

    #controls-container {
        width: 100%;
        height: auto;
        dock: bottom;
        background: $surface;
        padding: 1 0;
    }
    """

    BINDINGS = [
        ("space", "toggle_play", "Play/Pause"),
        ("left", "previous_track", "Previous"),
        ("right", "next_track", "Next"),
        ("q", "quit", "Quit"),
        ("r", "refresh", "Refresh"),
    ]

    TITLE = "Cambridge Audio"

    def __init__(self, host: str):
        """Initialize the app.

        Args:
            host: Device IP address
        """
        super().__init__()
        self.host = host
        self.client = None
        self._connected = False

    def compose(self) -> ComposeResult:
        """Create child widgets."""
        yield Header()
        with Container(id="main-container"):
            with Container(id="now-playing"):
                with Horizontal(id="now-playing-content"):
                    yield AlbumArt(id="album-art")
                    yield TrackInfoPanel(id="track-info")
            yield PlaybackProgress(id="progress")
            with Container(id="controls-container"):
                yield PlaybackControls(id="controls")
        yield StatusBar(id="status-bar")
        yield Footer()

    async def on_mount(self) -> None:
        """Called when app is mounted."""
        self.connect_to_device()

    @work(exclusive=True)
    async def connect_to_device(self) -> None:
        """Connect to the Cambridge Audio device."""
        status_bar = self.query_one("#status-bar", StatusBar)
        status_bar.status = f"Connecting to {self.host}..."

        try:
            self.client = create_client(self.host)
            await self.client.connect()
            self._connected = True

            info = await self.client.get_device_info()
            self.title = f"Cambridge Audio - {info.name}"
            status_bar.status = f"Connected to {info.name} ({info.model})"

            await self._update_state()
            self.start_streaming()

        except Exception as e:
            status_bar.status = f"Connection failed: {e}"
            self.notify(f"Failed to connect: {e}", severity="error")

    @work(exclusive=True, group="streaming")
    async def start_streaming(self) -> None:
        """Start streaming updates from the device."""
        if not self.client or not self._connected:
            return

        worker = get_current_worker()
        try:
            async for state in self.client.stream_updates():
                if worker.is_cancelled:
                    break
                self._apply_state(state)
        except Exception as e:
            self._handle_stream_error(e)

    def _handle_stream_error(self, error: Exception) -> None:
        """Handle streaming error."""
        status_bar = self.query_one("#status-bar", StatusBar)
        status_bar.status = f"Stream error: {error}"

    async def _update_state(self) -> None:
        """Fetch and update current state."""
        if not self.client:
            return

        try:
            state = await self.client.get_playback_state()
            self._apply_state(state)
        except Exception as e:
            status_bar = self.query_one("#status-bar", StatusBar)
            status_bar.status = f"Error: {e}"

    def _apply_state(self, state) -> None:
        """Apply playback state to UI."""
        album_art = self.query_one("#album-art", AlbumArt)
        track_info = self.query_one("#track-info", TrackInfoPanel)
        progress = self.query_one("#progress", PlaybackProgress)
        controls = self.query_one("#controls", PlaybackControls)

        controls.is_playing = state.state == PlaybackState.PLAYING

        if state.track:
            track_info.title = state.track.title or "Unknown Title"
            track_info.artist = state.track.artist or ""
            track_info.album = state.track.album or ""
            album_art.art_url = state.track.album_art_url

            progress.position = state.track.position or 0
            progress.duration = state.track.duration or 0

            quality_parts = []
            if state.track.codec:
                quality_parts.append(state.track.codec)
            if state.track.sample_rate:
                quality_parts.append(f"{state.track.sample_rate / 1000:.1f}kHz")
            if state.track.bitrate:
                quality_parts.append(f"{state.track.bitrate}kbps")
            if state.track.lossless:
                quality_parts.append("Lossless")
            track_info.quality = " / ".join(quality_parts)
        else:
            track_info.title = "Not Playing"
            track_info.artist = ""
            track_info.album = ""
            track_info.quality = ""
            album_art.art_url = None
            progress.position = 0
            progress.duration = 0

        track_info.source = state.source_name or state.source or ""

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses."""
        if not self.client or not self._connected:
            self.notify("Not connected", severity="warning")
            return

        button_id = event.button.id
        try:
            if button_id == "play-pause":
                await self.client.play_pause()
            elif button_id == "prev":
                await self.client.previous_track()
            elif button_id == "next":
                await self.client.next_track()
        except Exception as e:
            self.notify(f"Error: {e}", severity="error")

    async def action_toggle_play(self) -> None:
        """Toggle play/pause."""
        if self.client and self._connected:
            try:
                await self.client.play_pause()
            except Exception as e:
                self.notify(f"Error: {e}", severity="error")

    async def action_previous_track(self) -> None:
        """Skip to previous track."""
        if self.client and self._connected:
            try:
                await self.client.previous_track()
            except Exception as e:
                self.notify(f"Error: {e}", severity="error")

    async def action_next_track(self) -> None:
        """Skip to next track."""
        if self.client and self._connected:
            try:
                await self.client.next_track()
            except Exception as e:
                self.notify(f"Error: {e}", severity="error")

    async def action_refresh(self) -> None:
        """Refresh current state."""
        if self.client and self._connected:
            await self._update_state()

    async def on_unmount(self) -> None:
        """Called when app is unmounted."""
        if self.client:
            try:
                await self.client.disconnect()
            except Exception:
                pass


async def discover_and_select() -> Optional[str]:
    """Discover devices and let user select one."""
    print("Discovering Cambridge Audio devices...")
    devices = await discover_devices(timeout=5.0)

    if not devices:
        print("No devices found.")
        return None

    print(f"\nFound {len(devices)} device(s):\n")
    for i, device in enumerate(devices, 1):
        print(f"  {i}. {device.name} ({device.ip_address})")

    if len(devices) == 1:
        print(f"\nUsing {devices[0].name}")
        return devices[0].ip_address

    while True:
        try:
            choice = input("\nSelect device (1-{}): ".format(len(devices)))
            idx = int(choice) - 1
            if 0 <= idx < len(devices):
                return devices[idx].ip_address
        except (ValueError, KeyboardInterrupt):
            pass
        print("Invalid selection.")

    return None


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Cambridge Audio Streamer TUI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("ip", nargs="?", help="Device IP address")
    parser.add_argument(
        "--discover", "-d", action="store_true", help="Discover devices on network"
    )

    args = parser.parse_args()

    if args.discover or not args.ip:
        host = asyncio.run(discover_and_select())
        if not host:
            sys.exit(1)
    else:
        host = args.ip

    app = CambridgeTUI(host)
    app.run()


if __name__ == "__main__":
    main()
