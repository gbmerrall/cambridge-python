"""Example usage of Cambridge SMoIP library v2.

This script demonstrates the enhanced features including:
- Device discovery and verification
- Rich playback state information
- Complete playback controls
- Real-time updates with callbacks
- Preset and source management
- Audio quality metadata
"""

import asyncio
import json
from datetime import datetime
from cambridge_smoip import (
    discover_devices,
    verify_device,
    create_client,
    PlaybackState,
    DiscoveryMethod,
)


async def example_discovery():
    """Example: Discover and verify devices."""
    print("=" * 70)
    print("Example 1: Discovering Cambridge Audio devices")
    print("=" * 70)

    # Discover devices via UPnP
    devices = await discover_devices(timeout=5.0)

    if not devices:
        print("No devices found via UPnP.")
    else:
        print(f"Found {len(devices)} device(s) via UPnP:\n")
        for i, device in enumerate(devices, 1):
            print(f"{i}. {device.name}")
            print(f"   IP: {device.ip_address}:{device.port}")
            print(f"   Discovery method: {device.discovery_method.value}")

            # Try to verify and get full info
            print(f"   Verifying device...")
            verified = await verify_device(device.ip_address)
            if verified:
                print(f"   ✓ Verified!")
                print(f"   Model: {verified.model}")
                print(f"   Unit ID: {verified.unit_id}")
                print(f"   API Version: {verified.api_version}")
            else:
                print(f"   ✗ Could not verify")
            print()

    return devices


async def example_device_info(host: str):
    """Example: Get detailed device information."""
    print("=" * 70)
    print(f"Example 2: Device information for {host}")
    print("=" * 70)

    client = create_client(host)

    try:
        await client.connect()
        print("Connected!")

        # Get device info
        info = await client.get_device_info()
        print(f"\nDevice: {info.name}")
        print(f"Model: {info.model}")
        print(f"Manufacturer: {info.manufacturer}")
        print(f"Unit ID: {info.unit_id}")
        print(f"API Version: {info.api_version}")

        # Get available sources
        sources = await client.get_sources()
        print(f"\nAvailable sources ({len(sources)}):")
        for source in sources:
            print(f"  - {source.name} (ID: {source.id})")

        # Get presets
        presets = await client.get_presets()
        print(f"\nAvailable presets ({len(presets)}):")
        for preset in presets:
            print(f"  - {preset.name} (ID: {preset.preset_id})")
            if preset.state != "OK":
                print(f"    Status: {preset.state}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        await client.disconnect()


async def example_playback_state(host: str):
    """Example: Get detailed playback state."""
    print("=" * 70)
    print(f"Example 3: Playback state for {host}")
    print("=" * 70)

    client = create_client(host)

    try:
        await client.connect()
        state = await client.get_playback_state()

        print(f"\nPlayback State:")
        print(f"  Power: {'On' if state.power else 'Off'}")
        print(f"  State: {state.state.value.upper()}")
        print(f"  Source: {state.source_name or state.source or 'Unknown'}")

        if state.volume_percent is not None:
            print(f"  Volume: {state.volume_percent}%")
        if state.mute:
            print(f"  Muted: Yes")
        print(f"  Shuffle: {'On' if state.shuffle else 'Off'}")
        print(f"  Repeat: {'On' if state.repeat else 'Off'}")

        print(f"\nAvailable controls: {[c.value for c in state.controls]}")

        if state.track:
            print(f"\nTrack Information:")
            print(f"  Title: {state.track.title or 'Unknown'}")
            print(f"  Artist: {state.track.artist or 'Unknown'}")
            print(f"  Album: {state.track.album or 'Unknown'}")

            if state.track.source:
                print(f"  Source: {state.track.source}")

            if state.track.duration:
                minutes = state.track.duration // 60
                seconds = state.track.duration % 60
                print(f"  Duration: {minutes}:{seconds:02d}")

            if state.track.position is not None:
                minutes = state.track.position // 60
                seconds = state.track.position % 60
                print(f"  Position: {minutes}:{seconds:02d}")

            if state.track.station:
                print(f"  Station: {state.track.station}")

            # Audio quality info
            if state.track.sample_rate or state.track.bitrate or state.track.codec:
                print(f"\nAudio Quality:")
                if state.track.sample_rate:
                    print(f"  Sample Rate: {state.track.sample_rate} Hz")
                if state.track.bitrate:
                    print(f"  Bitrate: {state.track.bitrate} kbps")
                if state.track.codec:
                    print(f"  Codec: {state.track.codec}")
                if state.track.lossless is not None:
                    print(f"  Lossless: {state.track.lossless}")
                if state.track.sample_format:
                    print(f"  Format: {state.track.sample_format}")

        # Get as JSON
        print(f"\n" + "=" * 70)
        print("JSON representation:")
        print("=" * 70)
        print(json.dumps(state.to_dict(), indent=2))

    except Exception as e:
        print(f"Error: {e}")
    finally:
        await client.disconnect()


async def example_playback_controls(host: str):
    """Example: Playback controls."""
    print("=" * 70)
    print(f"Example 4: Playback controls for {host}")
    print("=" * 70)

    client = create_client(host)

    try:
        await client.connect()
        print("Connected!")

        # Check current state
        state = await client.get_playback_state()
        print(f"\nCurrent state: {state.state.value}")

        if state.state == PlaybackState.PLAYING:
            print("Device is playing. Pausing...")
            await client.pause()
            await asyncio.sleep(1)
        elif state.state in (PlaybackState.PAUSED, PlaybackState.STOPPED, PlaybackState.IDLE):
            print("Device is paused/stopped. Starting playback...")
            await client.play()
            await asyncio.sleep(1)

        # Skip to next track
        if "next_track" in [c.value for c in state.controls]:
            print("\nSkipping to next track...")
            await client.next_track()
            await asyncio.sleep(2)

        # Get new state
        state = await client.get_playback_state()
        print(f"\nNew state: {state.state.value}")
        if state.track:
            print(f"Now playing: {state.track.title} - {state.track.artist}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        await client.disconnect()


async def example_volume_control(host: str):
    """Example: Volume control."""
    print("=" * 70)
    print(f"Example 5: Volume control for {host}")
    print("=" * 70)

    client = create_client(host)

    try:
        await client.connect()

        # Get current volume
        state = await client.get_playback_state()
        current_volume = state.volume_percent
        print(f"Current volume: {current_volume}%")

        # Volume up
        print("\nIncreasing volume by one step...")
        await client.volume_up()
        await asyncio.sleep(1)

        state = await client.get_playback_state()
        print(f"New volume: {state.volume_percent}%")

        # Volume down
        print("\nDecreasing volume by one step...")
        await client.volume_down()
        await asyncio.sleep(1)

        state = await client.get_playback_state()
        print(f"New volume: {state.volume_percent}%")

        # Set specific volume
        print(f"\nSetting volume to 50%...")
        await client.set_volume(50)
        await asyncio.sleep(1)

        state = await client.get_playback_state()
        print(f"Volume set to: {state.volume_percent}%")

        # Mute
        print("\nMuting...")
        await client.set_mute(True)
        await asyncio.sleep(1)

        state = await client.get_playback_state()
        print(f"Muted: {state.mute}")

        print("\nUnmuting...")
        await client.set_mute(False)
        await asyncio.sleep(1)

        state = await client.get_playback_state()
        print(f"Muted: {state.mute}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        await client.disconnect()


async def example_realtime_updates(host: str):
    """Example: Real-time state updates with callback."""
    print("=" * 70)
    print(f"Example 6: Real-time updates for {host}")
    print("=" * 70)

    client = create_client(host)

    # Define callback function
    async def state_callback(state):
        """Called when state changes."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"\n[{timestamp}] State Update:")

        if state.track:
            print(f"  Track: {state.track.title} - {state.track.artist}")
        print(f"  State: {state.state.value.upper()}")
        print(f"  Source: {state.source_name}")

        if state.track and state.track.position is not None:
            minutes = state.track.position // 60
            seconds = state.track.position % 60
            print(f"  Position: {minutes}:{seconds:02d}")

    try:
        await client.connect()
        print("Connected! Registering for updates...")

        # Register callback
        await client.register_state_callback(state_callback)

        print("\nMonitoring for 30 seconds...")
        print("Use the StreamMagic app or device controls to change playback.")
        print("-" * 70)

        # Stream updates
        count = 0
        async for state in client.stream_updates():
            count += 1

            # Stop after 30 seconds or 20 updates
            if count >= 20:
                print("\nReceived 20 updates. Stopping...")
                break

        print("\nMonitoring stopped.")

    except KeyboardInterrupt:
        print("\nInterrupted by user.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        await client.disconnect()
        print("\nDisconnected.")


async def example_source_and_preset_control(host: str):
    """Example: Source and preset control."""
    print("=" * 70)
    print(f"Example 7: Source and preset control for {host}")
    print("=" * 70)

    client = create_client(host)

    try:
        await client.connect()

        # List available sources
        sources = await client.get_sources()
        print(f"\nAvailable sources:")
        for source in sources:
            print(f"  - {source.name} (ID: {source.id})")

        # Get current source
        state = await client.get_playback_state()
        print(f"\nCurrent source: {state.source_name}")

        # Switch to first available source
        if sources and sources[0].id != state.source:
            print(f"\nSwitching to {sources[0].name}...")
            await client.set_source(sources[0].id)
            await asyncio.sleep(2)

            state = await client.get_playback_state()
            print(f"New source: {state.source_name}")

        # List presets
        presets = await client.get_presets()
        if presets:
            print(f"\nAvailable presets:")
            for preset in presets[:5]:  # Show first 5
                print(f"  - {preset.name} (ID: {preset.preset_id})")
                if preset.art_url:
                    print(f"    Art: {preset.art_url}")

            # Play first preset
            print(f"\nPlaying preset: {presets[0].name}...")
            await client.recall_preset(presets[0].preset_id)
            await asyncio.sleep(3)

            state = await client.get_playback_state()
            print(f"Now playing: {state.track.title if state.track else 'Unknown'}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        await client.disconnect()


async def example_shuffle_repeat(host: str):
    """Example: Shuffle and repeat control."""
    print("=" * 70)
    print(f"Example 8: Shuffle and repeat for {host}")
    print("=" * 70)

    client = create_client(host)

    try:
        await client.connect()

        # Get current state
        state = await client.get_playback_state()
        print(f"\nCurrent shuffle: {'On' if state.shuffle else 'Off'}")
        print(f"Current repeat: {'On' if state.repeat else 'Off'}")

        # Toggle shuffle
        print(f"\nToggling shuffle...")
        await client.set_shuffle(not state.shuffle)
        await asyncio.sleep(1)

        state = await client.get_playback_state()
        print(f"New shuffle: {'On' if state.shuffle else 'Off'}")

        # Toggle repeat
        print(f"\nToggling repeat...")
        await client.set_repeat(not state.repeat)
        await asyncio.sleep(1)

        state = await client.get_playback_state()
        print(f"New repeat: {'On' if state.repeat else 'Off'}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        await client.disconnect()


async def main():
    """Run all examples."""
    # Example 1: Discovery
    devices = await example_discovery()

    # Use a device IP (from discovery or known)
    test_host = devices[0].ip_address if devices else "192.168.86.119"

    print(f"\nUsing device: {test_host}\n")

    # Example 2: Device info
    await example_device_info(test_host)

    # Example 3: Playback state
    await example_playback_state(test_host)

    # Example 4: Playback controls (uncomment to test)
    # await example_playback_controls(test_host)

    # Example 5: Volume control (uncomment to test)
    # await example_volume_control(test_host)

    # Example 6: Real-time updates (uncomment to test)
    # await example_realtime_updates(test_host)

    # Example 7: Source and preset control (uncomment to test)
    # await example_source_and_preset_control(test_host)

    # Example 8: Shuffle and repeat (uncomment to test)
    # await example_shuffle_repeat(test_host)


if __name__ == "__main__":
    asyncio.run(main())
