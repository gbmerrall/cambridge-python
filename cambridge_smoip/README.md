# Cambridge SMoIP Package

A comprehensive Python library for Cambridge Audio devices.

## Installation

```bash
pip install aiostreammagic
```

## Quick Start

```python
from cambridge_smoip import create_client

# Create and connect
client = create_client("192.168.1.100")
await client.connect()

# Get playback state
state = await client.get_playback_state()
print(f"Now playing: {state.track.title}")

# Control playback
await client.play_pause()
await client.volume_up()
await client.next_track()

# Disconnect
await client.disconnect()
```

## Modules

### `models`
Data structures and enums:
- `PlaybackState` - Playback state enumeration
- `DiscoveryMethod` - Discovery method enumeration
- `TrackInfo` - Track metadata
- `DeviceInfo` - Device information
- `PlaybackStateInfo` - Complete playback state

### `client`
Client implementation:
- `CambridgeSmoIPClient` - Main client class
- `create_client()` - Factory function

### `discovery`
Device discovery:
- `discover_devices()` - Discover devices on network
- `verify_device()` - Verify device at specific IP
- `UPnPDiscovery` - UPnP discovery class
