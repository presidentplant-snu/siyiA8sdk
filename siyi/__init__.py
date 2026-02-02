"""SIYI A8 Mini Camera SDK - Simplified UDP-only implementation."""

from .camera import SIYICamera
from .enums import (
    GimbalMode, CenterPosition, 
    VideoEncType, StreamType, FunctionType
)
from .commands import (
    FirmwareVersion, HardwareID, AttitudeData, 
    CameraStatus, EncodingParams
)

__version__ = "0.1.0"
__author__ = "PresidentPlant"

__all__ = [
    # Main class
    "SIYICamera",
    
    # Enums
    "GimbalMode",
    "CenterPosition", 
    "VideoEncType",
    "StreamType",
    "FunctionType",
    
    # Data classes
    "FirmwareVersion",
    "HardwareID",
    "AttitudeData",
    "CameraStatus",
    "EncodingParams",
]
