# Cambridge Audio SMoIP Client Library

A Python library for controlling Cambridge Audio network streamers via the SMoIP (StreamMagic over IP) protocol.

The end goal is to wire up some LEDs for album artwork but in the interim I've created a super
simple TUI app because why not.

## Features

- **UPnP Device Discovery**: Automatically discover Cambridge Audio devices on your network
- **Direct Connection**: Connect directly to a device by IP address
- **Full Playback Control**: Play, pause, skip, seek, volume, mute, shuffle, repeat
- **Source & Preset Management**: Switch inputs and recall presets
- **Real-time Updates**: Stream track metadata updates in real-time
- **Structured Data**: Well-defined data structures for track and playback information
- **Async/Await**: Fully async for efficient, non-blocking operations
- **CLI Tools**: Command-line interface for quick control
- **TUI Application**: Terminal UI with album art display


## Quick Start

### Import

```python
from cambridge_smoip import (
    create_client,
    discover_devices,
    verify_device,
    PlaybackState,
    PlaybackStateInfo,
    TrackInfo,
    DeviceInfo,
)
```

### Discovery

```python
# Discover devices on network
devices = await discover_devices(timeout=5.0)

for device in devices:
    print(f"Found: {device.name} at {device.ip_address}")

# Verify specific device
info = await verify_device("192.168.1.100")
```

### Connect to a Device

```python
client = create_client("192.168.1.100")
await client.connect()

# ... use the client ...

await client.disconnect()
```

### Get Playback State

```python
state = await client.get_playback_state()

# Access state
print(f"State: {state.state.value}")      # PLAYING, PAUSED, etc.
print(f"Power: {state.power}")
print(f"Source: {state.source_name}")

# Access track info
if state.track:
    print(f"Title: {state.track.title}")
    print(f"Artist: {state.track.artist}")
    print(f"Album: {state.track.album}")
    print(f"Duration: {state.track.duration}")
    print(f"Position: {state.track.position}")

# Audio quality
if state.track.sample_rate:
    print(f"Sample Rate: {state.track.sample_rate} Hz")
if state.track.bitrate:
    print(f"Bitrate: {state.track.bitrate} kbps")
if state.track.codec:
    print(f"Codec: {state.track.codec}")
if state.track.lossless:
    print(f"Lossless: Yes")

# Volume
print(f"Volume: {state.volume_percent}%")
print(f"Muted: {state.mute}")

# Modes
print(f"Shuffle: {state.shuffle}")
print(f"Repeat: {state.repeat}")

# Available controls
print(f"Controls: {[c.value for c in state.controls]}")
```

## Playback Controls

```python
# Transport controls
await client.play()
await client.pause()
await client.stop()
await client.play_pause()
await client.next_track()
await client.previous_track()

# Seek to position (seconds)
await client.seek(120)  # Seek to 2:00
```

## Volume Control

```python
# Step volume
await client.volume_up()
await client.volume_down()

# Set volume (0-100)
await client.set_volume(50)

# Mute
await client.set_mute(True)   # Mute
await client.set_mute(False)  # Unmute
```

## Source Control

```python
# Get available sources
sources = await client.get_sources()
for source in sources:
    print(f"{source.name} ({source.id})")

# Set by ID
await client.set_source("MEDIA_PLAYER")

# Set by name
await client.set_source_by_name("Internet Radio")

# Get current source
state = await client.get_playback_state()
print(f"Current source: {state.source_name}")
```

## Preset Control

```python
# Get presets
presets = await client.get_presets()
for preset in presets:
    print(f"{preset.preset_id}: {preset.name}")

# Recall preset
await client.recall_preset(1)  # Recall preset #1
```

## Radio Control

```python
# Play by URL
await client.play_radio_url("http://example.com/stream.mp3")

# Play from Airable
await client.play_radio_airable(12345)
```

## Shuffle & Repeat

```python
# Shuffle
await client.set_shuffle(True)   # Enable shuffle
await client.set_shuffle(False)  # Disable shuffle

# Repeat
await client.set_repeat(True)    # Enable repeat
await client.set_repeat(False)   # Disable repeat
```

## Power Control

```python
await client.power_on()
await client.power_off()
```

## Real-time Updates

```python
# Method 1: Using callback
async def on_update(state: PlaybackStateInfo):
    print(f"New state: {state.state.value}")
    if state.track:
        print(f"Track: {state.track.title}")

await client.register_state_callback(on_update)

# Method 2: Using async iterator
async for state in client.stream_updates():
    print(f"State: {state.state.value}")
    if state.track:
        print(f"Track: {state.track.title}")

    # Break when needed
    if some_condition:
        break
```

## Device Info

```python
# Get device information
device_info = await client.get_device_info()
print(f"Name: {device_info.name}")
print(f"Model: {device_info.model}")
print(f"Manufacturer: {device_info.manufacturer}")
print(f"Unit ID: {device_info.unit_id}")
print(f"API Version: {device_info.api_version}")
```

## Convert to Dictionary

```python
state = await client.get_playback_state()
data = state.to_dict()

if state.track:
    track_data = state.track.to_dict()
```

## Full Example

```python
import asyncio
from cambridge_smoip import create_client

async def main():
    # Connect
    client = create_client("192.168.1.100")
    await client.connect()

    # Get state
    state = await client.get_playback_state()
    print(f"Now playing: {state.track.title}")

    # Control
    await client.volume_up()

    # Monitor
    async for new_state in client.stream_updates():
        print(f"State changed: {new_state.state.value}")
        break

    # Disconnect
    await client.disconnect()

asyncio.run(main())
```

## CLI Usage

```bash
# Discover devices
python cambridge_v2_cli.py discover

# Get device info
python cambridge_v2_cli.py info 192.168.1.100

# Get status
python cambridge_v2_cli.py status 192.168.1.100
python cambridge_v2_cli.py status 192.168.1.100 --json

# Monitor updates
python cambridge_v2_cli.py monitor 192.168.1.100

# Playback control
python cambridge_v2_cli.py play 192.168.1.100
python cambridge_v2_cli.py pause 192.168.1.100
python cambridge_v2_cli.py stop 192.168.1.100
python cambridge_v2_cli.py next 192.168.1.100
python cambridge_v2_cli.py prev 192.168.1.100

# Volume
python cambridge_v2_cli.py volume 192.168.1.100 50
python cambridge_v2_cli.py volume-up 192.168.1.100
python cambridge_v2_cli.py volume-down 192.168.1.100
python cambridge_v2_cli.py mute 192.168.1.100 [on|off]

# Sources and presets
python cambridge_v2_cli.py sources 192.168.1.100
python cambridge_v2_cli.py set-source 192.168.1.100 "Internet Radio"
python cambridge_v2_cli.py presets 192.168.1.100
python cambridge_v2_cli.py preset 192.168.1.100 1
```

## TUI Application

A terminal user interface with album art display, now playing info, and playback controls.

```bash
# Discover and connect
python cambridge_tui.py --discover

# Connect directly
python cambridge_tui.py 192.168.1.100
```

**Keyboard shortcuts:**
- `Space` - Play/Pause
- `Left` - Previous track
- `Right` - Next track
- `R` - Refresh
- `Q` - Quit

## API Reference

### DeviceInfo

Information about a discovered device.

| Attribute | Type | Description |
|-----------|------|-------------|
| `ip_address` | str | Device IP address |
| `port` | int | Device port (default: 80) |
| `name` | str | Device name |
| `model` | str | Device model |
| `manufacturer` | str | Manufacturer name |
| `unit_id` | str | Unique device ID |
| `api_version` | str | API version |
| `discovery_method` | DiscoveryMethod | How device was found |

### TrackInfo

Track metadata structure.

| Attribute | Type | Description |
|-----------|------|-------------|
| `title` | str | Track title |
| `artist` | str | Artist name |
| `album` | str | Album name |
| `album_art_url` | str | URL to album art |
| `duration` | int | Duration in seconds |
| `position` | int | Current position in seconds |
| `station` | str | Radio station name |
| `sample_rate` | int | Sample rate in Hz |
| `bitrate` | int | Bitrate in kbps |
| `codec` | str | Audio codec |
| `lossless` | bool | Lossless audio flag |
| `sample_format` | str | Sample format |

### PlaybackStateInfo

Complete playback state.

| Attribute | Type | Description |
|-----------|------|-------------|
| `state` | PlaybackState | Current state (PLAYING, PAUSED, etc.) |
| `track` | TrackInfo | Current track info |
| `power` | bool | Power state |
| `source` | str | Current source ID |
| `source_name` | str | Current source name |
| `volume_percent` | int | Volume level (0-100) |
| `mute` | bool | Mute state |
| `shuffle` | bool | Shuffle enabled |
| `repeat` | bool | Repeat enabled |
| `controls` | list | Available transport controls |

### CambridgeSmoIPClient

Main client for device communication.

| Method | Description |
|--------|-------------|
| `connect()` | Connect to device |
| `disconnect()` | Disconnect from device |
| `get_device_info()` | Get device information |
| `get_sources()` | Get available sources |
| `get_presets()` | Get available presets |
| `get_playback_state()` | Get current playback state |
| `play()` | Start playback |
| `pause()` | Pause playback |
| `stop()` | Stop playback |
| `play_pause()` | Toggle play/pause |
| `next_track()` | Skip to next track |
| `previous_track()` | Skip to previous track |
| `seek(position)` | Seek to position |
| `volume_up()` | Increase volume |
| `volume_down()` | Decrease volume |
| `set_volume(level)` | Set volume (0-100) |
| `set_mute(mute)` | Set mute state |
| `set_shuffle(shuffle)` | Set shuffle mode |
| `set_repeat(repeat)` | Set repeat mode |
| `set_source(source_id)` | Set source by ID |
| `set_source_by_name(name)` | Set source by name |
| `recall_preset(preset_id)` | Recall preset |
| `power_on()` | Power on device |
| `power_off()` | Power off device |
| `register_state_callback(callback)` | Register update callback |
| `stream_updates()` | Async iterator of state updates |

## Example: Building a Web App

```python
from fastapi import FastAPI
from cambridge_smoip import create_client

app = FastAPI()
client = create_client("192.168.1.100")

@app.on_event("startup")
async def startup():
    await client.connect()

@app.on_event("shutdown")
async def shutdown():
    await client.disconnect()

@app.get("/now-playing")
async def now_playing():
    state = await client.get_playback_state()
    if state.track:
        return state.track.to_dict()
    return {"error": "No track playing"}

@app.get("/status")
async def status():
    state = await client.get_playback_state()
    return {
        "state": state.state.value,
        "source": state.source_name,
        "volume": state.volume_percent,
    }

@app.post("/play")
async def play():
    await client.play()
    return {"status": "ok"}

@app.post("/pause")
async def pause():
    await client.pause()
    return {"status": "ok"}
```

## Compatibility

Tested with Cambridge Audio MXN10. Should work with other Cambridge Audio devices that support SMoIP/StreamMagic.

## Requirements

- Python 3.8+
- aiostreammagic
- textual (for TUI)
- textual-image (for TUI album art)

## License

MIT
