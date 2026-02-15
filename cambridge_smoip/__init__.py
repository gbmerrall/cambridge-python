"""Cambridge Audio SMoIP Client Library v2.

A comprehensive Python library for Cambridge Audio devices that wraps
the aiostreammagic library with additional convenience features including
UPnP discovery, simplified APIs, and enhanced data structures.
"""

from .models import (
    PlaybackState,
    DiscoveryMethod,
    TrackInfo,
    DeviceInfo,
    PlaybackStateInfo,
)
from .client import CambridgeSmoIPClient, create_client
from .discovery import discover_devices, verify_device, UPnPDiscovery

from . import __about__

__version__ = __about__.__version__
__author__ = __about__.__author__
__license__ = __about__.__license__

__all__ = [
    # Models
    "PlaybackState",
    "DiscoveryMethod",
    "TrackInfo",
    "DeviceInfo",
    "PlaybackStateInfo",
    # Client
    "CambridgeSmoIPClient",
    "create_client",
    # Discovery
    "discover_devices",
    "verify_device",
    "UPnPDiscovery",
    # Metadata
    "__version__",
    "__author__",
    "__license__",
]
