#!/usr/bin/env python3
"""Command-line interface for Cambridge Audio SMoIP v2.

Usage:
    cambridge-v2 discover           # Discover devices
    cambridge-v2 info <ip>         # Get device info
    cambridge-v2 status <ip>       # Get playback status
    cambridge-v2 monitor <ip>      # Monitor for updates
    cambridge-v2 play <ip>         # Play
    cambridge-v2 pause <ip>        # Pause
    cambridge-v2 stop <ip>         # Stop
    cambridge-v2 next <ip>         # Next track
    cambridge-v2 prev <ip>         # Previous track
    cambridge-v2 sources <ip>      # List sources
    cambridge-v2 presets <ip>      # List presets
    cambridge-v2 set-source <ip> <source>  # Set source
    cambridge-v2 preset <ip> <id>  # Play preset
    cambridge-v2 volume <ip> <0-100>  # Set volume
    cambridge-v2 volume-up <ip>    # Volume up
    cambridge-v2 volume-down <ip>  # Volume down
    cambridge-v2 mute <ip> [on|off]     # Mute/unmute
"""

import asyncio
import argparse
import json
import sys
from datetime import datetime

from cambridge_smoip import (
    discover_devices,
    create_client,
    PlaybackState,
)


def format_duration(seconds: int) -> str:
    """Format duration as MM:SS."""
    if seconds is None:
        return "Unknown"
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes}:{secs:02d}"


def format_state(state: "PlaybackStateInfo") -> str:
    """Format playback state for display."""
    lines = [
        f"Device: Powered {'On' if state.power else 'Off'}",
        f"State: {state.state.value.upper()}",
        f"Source: {state.source_name or state.source or 'Unknown'}",
    ]

    if state.volume_percent is not None:
        mute_str = " (MUTED)" if state.mute else ""
        lines.append(f"Volume: {state.volume_percent}%{mute_str}")

    if state.shuffle:
        lines.append("Shuffle: On")
    if state.repeat:
        lines.append("Repeat: On")

    if state.track:
        lines.append("")
        lines.append("Track Information:")

        if state.track.title:
            lines.append(f"  Title: {state.track.title}")
        if state.track.artist:
            lines.append(f"  Artist: {state.track.artist}")
        if state.track.album:
            lines.append(f"  Album: {state.track.album}")

        if state.track.station:
            lines.append(f"  Station: {state.track.station}")

        if state.track.duration:
            lines.append(f"  Duration: {format_duration(state.track.duration)}")

        if state.track.position is not None:
            lines.append(f"  Position: {format_duration(state.track.position)}")

        # Audio quality
        quality = []
        if state.track.sample_rate:
            quality.append(f"{state.track.sample_rate} Hz")
        if state.track.bitrate:
            quality.append(f"{state.track.bitrate} kbps")
        if state.track.codec:
            quality.append(state.track.codec)
        if state.track.lossless:
            quality.append("Lossless")

        if quality:
            lines.append("")
            lines.append(f"  Quality: {', '.join(quality)}")

    return "\n".join(lines)


async def cmd_discover(args):
    """Discover devices."""
    print("Discovering Cambridge Audio devices...\n")
    devices = await discover_devices(timeout=args.timeout)

    if not devices:
        print("No devices found.")
        return 1

    print(f"Found {len(devices)} device(s):\n")
    for i, device in enumerate(devices, 1):
        print(f"{i}. {device.name}")
        print(f"   IP Address: {device.ip_address}")
        print(f"   Discovery: {device.discovery_method.value}\n")

    return 0


async def cmd_info(args):
    """Get device info."""
    try:
        async with create_client(args.ip) as client:
            info = await client.get_device_info()

            print(f"Device: {info.name}")
            print(f"Model: {info.model}")
            print(f"Manufacturer: {info.manufacturer}")
            print(f"Unit ID: {info.unit_id}")
            print(f"API Version: {info.api_version}")

        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


async def cmd_status(args):
    """Get playback status."""
    try:
        async with create_client(args.ip) as client:
            state = await client.get_playback_state()

            if args.json:
                print(json.dumps(state.to_dict(), indent=2))
            else:
                print(format_state(state))

        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


async def cmd_monitor(args):
    """Monitor for updates."""
    client = create_client(args.ip)

    try:
        await client.connect()
        print(f"Connected to {args.ip}")
        print("Monitoring for updates...\n")

        state = await client.get_playback_state()
        print(format_state(state))
        print("\n" + "-" * 70)

        count = 0
        async for new_state in client.stream_updates():
            count += 1
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"\n[{timestamp}] Update #{count}")
            print(format_state(new_state))
            print("-" * 70)

            if args.max_updates and count >= args.max_updates:
                break

        print(f"\nReceived {count} update(s)")
        await client.disconnect()
        return 0

    except KeyboardInterrupt:
        print("\n\nInterrupted by user.")
        await client.disconnect()
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


async def cmd_play(args):
    """Play."""
    try:
        async with create_client(args.ip) as client:
            await client.play()
            print("Playback started")
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


async def cmd_pause(args):
    """Pause."""
    try:
        async with create_client(args.ip) as client:
            await client.pause()
            print("Playback paused")
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


async def cmd_stop(args):
    """Stop."""
    try:
        async with create_client(args.ip) as client:
            await client.stop()
            print("Playback stopped")
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


async def cmd_next(args):
    """Next track."""
    try:
        async with create_client(args.ip) as client:
            await client.next_track()
            print("Skipped to next track")
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


async def cmd_prev(args):
    """Previous track."""
    try:
        async with create_client(args.ip) as client:
            await client.previous_track()
            print("Skipped to previous track")
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


async def cmd_sources(args):
    """List sources."""
    try:
        async with create_client(args.ip) as client:
            sources = await client.get_sources()
            state = await client.get_playback_state()

            print(f"Available sources ({len(sources)}):\n")
            for source in sources:
                current = " (current)" if source.id == state.source else ""
                print(f"  {source.name}{current}")

        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


async def cmd_presets(args):
    """List presets."""
    try:
        async with create_client(args.ip) as client:
            presets = await client.get_presets()

            print(f"Available presets ({len(presets)}):\n")
            for preset in presets:
                status = f" [{preset.state}]" if preset.state != "OK" else ""
                print(f"  {preset.preset_id}: {preset.name}{status}")

        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


async def cmd_set_source(args):
    """Set source."""
    try:
        async with create_client(args.ip) as client:
            # Try by name first, then by ID
            try:
                await client.set_source_by_name(args.source)
                print(f"Switched to source: {args.source}")
            except ValueError:
                # Try as ID
                await client.set_source(args.source)
                print(f"Switched to source ID: {args.source}")

        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


async def cmd_preset(args):
    """Play preset."""
    try:
        async with create_client(args.ip) as client:
            preset_id = int(args.preset_id)
            await client.recall_preset(preset_id)
            print(f"Playing preset {preset_id}")

        return 0
    except ValueError:
        print(f"Invalid preset ID: {args.preset_id}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


async def cmd_volume(args):
    """Set volume."""
    client = create_client(args.ip)

    try:
        await client.connect()
        volume = int(args.level)
        if not 0 <= volume <= 100:
            print("Volume must be between 0 and 100", file=sys.stderr)
            return 1
        await client.set_volume(volume)
        print(f"Volume set to {volume}%")
        await client.disconnect()
        return 0
    except ValueError:
        print(f"Invalid volume level: {args.level}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


async def cmd_volume_up(args):
    """Volume up."""
    try:
        async with create_client(args.ip) as client:
            await client.volume_up()
            print("Volume increased")

        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


async def cmd_volume_down(args):
    """Volume down."""
    try:
        async with create_client(args.ip) as client:
            await client.volume_down()
            print("Volume decreased")

        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


async def cmd_mute(args):
    """Mute."""
    try:
        async with create_client(args.ip) as client:
            if args.state == "on":
                await client.set_mute(True)
                print("Muted")
            elif args.state == "off":
                await client.set_mute(False)
                print("Unmuted")
            else:
                # Toggle
                state = await client.get_playback_state()
                new_mute = not state.mute
                await client.set_mute(new_mute)
                print(f"Muted: {new_mute}")

        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Cambridge Audio SMoIP v2 Command-Line Interface",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Discover
    discover_parser = subparsers.add_parser("discover", help="Discover devices")
    discover_parser.add_argument("--timeout", type=float, default=5.0, help="Discovery timeout")

    # Info
    info_parser = subparsers.add_parser("info", help="Get device info")
    info_parser.add_argument("ip", help="Device IP address")

    # Status
    status_parser = subparsers.add_parser("status", help="Get playback status")
    status_parser.add_argument("ip", help="Device IP address")
    status_parser.add_argument("--json", action="store_true", help="Output as JSON")

    # Monitor
    monitor_parser = subparsers.add_parser("monitor", help="Monitor for updates")
    monitor_parser.add_argument("ip", help="Device IP address")
    monitor_parser.add_argument("--max-updates", type=int, help="Max updates to receive")

    # Playback controls
    subparsers.add_parser("play", help="Start playback")
    subparsers.add_parser("pause", help="Pause playback")
    subparsers.add_parser("stop", help="Stop playback")
    subparsers.add_parser("next", help="Next track")
    subparsers.add_parser("prev", help="Previous track")

    # Sources
    sources_parser = subparsers.add_parser("sources", help="List sources")
    sources_parser.add_argument("ip", help="Device IP address")

    set_source_parser = subparsers.add_parser("set-source", help="Set source")
    set_source_parser.add_argument("ip", help="Device IP address")
    set_source_parser.add_argument("source", help="Source name or ID")

    # Presets
    presets_parser = subparsers.add_parser("presets", help="List presets")
    presets_parser.add_argument("ip", help="Device IP address")

    preset_parser = subparsers.add_parser("preset", help="Play preset")
    preset_parser.add_argument("ip", help="Device IP address")
    preset_parser.add_argument("preset_id", help="Preset ID")

    # Volume
    volume_parser = subparsers.add_parser("volume", help="Set volume")
    volume_parser.add_argument("ip", help="Device IP address")
    volume_parser.add_argument("level", help="Volume level (0-100)")

    subparsers.add_parser("volume-up", help="Volume up")
    subparsers.add_parser("volume-down", help="Volume down")

    # Mute
    mute_parser = subparsers.add_parser("mute", help="Mute control")
    mute_parser.add_argument("ip", help="Device IP address")
    mute_parser.add_argument("state", nargs="?", choices=["on", "off"], help="on/off (default: toggle)")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    # Map commands to functions
    commands = {
        "discover": cmd_discover,
        "info": cmd_info,
        "status": cmd_status,
        "monitor": cmd_monitor,
        "play": cmd_play,
        "pause": cmd_pause,
        "stop": cmd_stop,
        "next": cmd_next,
        "prev": cmd_prev,
        "sources": cmd_sources,
        "presets": cmd_presets,
        "set-source": cmd_set_source,
        "preset": cmd_preset,
        "volume": cmd_volume,
        "volume-up": cmd_volume_up,
        "volume-down": cmd_volume_down,
        "mute": cmd_mute,
    }

    # Run the command
    coro = commands[args.command](args)
    return asyncio.run(coro)


if __name__ == "__main__":
    sys.exit(main())
