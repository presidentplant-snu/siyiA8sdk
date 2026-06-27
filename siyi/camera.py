"""Main SIYI Camera class"""

from typing import Optional
from .connection import UDPConnection
from .commands import (
    FirmwareVersion, HardwareID, AttitudeData, CameraStatus, 
    EncodingParams,
    encode_gimbal_rotation, encode_center, encode_function,
    encode_set_attitude, encode_set_encoding,
    encode_request_encoding,
    encode_set_ip, parse_ip_address
)
from .enums import GimbalMode, CenterPosition, FunctionType, StreamType, VideoEncType
#from .exceptions import CommandError
import math
import struct

class SIYICamera:
    """High-level interface for SIYI A8 Mini camera."""
    
    def __init__(self, ip: str = "192.168.144.25", timeout: float = 1.0):
        """
        Initialize camera interface.
        
        Args:
            ip: Camera IP address
            port: Camera UDP port
            timeout: Command timeout in seconds
        """
        self._conn = UDPConnection(ip, timeout)
        self._connected = False
    
    def connect(self):
        """Establish connection to camera."""
        self._conn.connect()
        self._connected = True
    
    def disconnect(self):
        """Close connection to camera."""
        self._conn.disconnect()
        self._connected = False
    
    def is_connected(self) -> bool:
        """Check if connected to camera."""
        return self._connected
    
    # ==================== System Information ====================
    
    def get_firmware_version(self) -> FirmwareVersion:
        """Get firmware version information (0x01)."""
        response = self._conn.send_command(0x01)
        return FirmwareVersion.from_bytes(response)
    
    def get_hardware_id(self) -> HardwareID:
        """Get hardware ID information (0x02)."""
        response = self._conn.send_command(0x02)
        return HardwareID.from_bytes(response)
    
    def get_status(self) -> CameraStatus:
        """Get camera system status (0x0A)."""
        response = self._conn.send_command(0x0A)
        return CameraStatus.from_bytes(response)
    
    def get_gimbal_mode(self) -> int:
        """Get current gimbal mode (0x19). Returns 0=Lock, 1=Follow, 2=FPV."""
        response = self._conn.send_command(0x19)
        if response and len(response) > 0:
            return response[0]
        raise ValueError
    
    # ==================== Gimbal Control ====================
    
    def rotate(self, yaw: int, pitch: int):
        """
        Rotate gimbal (set velocity) (0x07).
        
        Args:
            yaw: -100 to 100 (negative=left, positive=right)
            pitch: -100 to 100 (negative=down, positive=up)
        """
        data = encode_gimbal_rotation(yaw, pitch)
        self._conn.send_command(0x07, data)
    
    def stop_rotation(self):
        """Stop gimbal rotation."""
        self.rotate(0, 0)
    
    def center(self, position: CenterPosition = CenterPosition.CENTER):
        """
        Center gimbal to preset position (0x08).
        
        Args:
            position: CenterPosition enum value
        """
        data = encode_center(position)
        self._conn.send_command(0x08, data)
    
    def get_attitude(self) -> AttitudeData:
        """Get current gimbal attitude (0x0D)."""
        response = self._conn.send_command(0x0D)
        return AttitudeData.from_bytes(response)
    
    def set_attitude(self, yaw: float, pitch: float) -> AttitudeData:
        """
        Set gimbal attitude angles (0x0E).
        
        Args:
            yaw: Target yaw angle in degrees (-135.0 to 135.0)
            pitch: Target pitch angle in degrees (-90.0 to 25.0)
        
        Returns:
            Current attitude after setting
        """
        data = encode_set_attitude(yaw, pitch)
        response = self._conn.send_command(0x0E, data)
        return AttitudeData.from_bytes_ack(response)
    
    def set_mode(self, mode: GimbalMode):
        """
        Set gimbal mode (0x0C).
        
        Args:
            mode: GimbalMode enum (LOCK, FOLLOW, FPV)
        """
        func_map = {
            GimbalMode.LOCK: FunctionType.LOCK_MODE,
            GimbalMode.FOLLOW: FunctionType.FOLLOW_MODE,
            GimbalMode.FPV: FunctionType.FPV_MODE
        }
        data = encode_function(func_map[mode])
        self._conn.send_command(0x0C, data, need_ack=False)
    
    # ==================== Video Settings ====================
    
    def get_encoding_params(self, stream: StreamType) -> EncodingParams:
        """Get video encoding parameters (0x20)."""
        data = encode_request_encoding(stream)
        response = self._conn.send_command(0x20, data)
        return EncodingParams.from_bytes(response)
    
    def set_encoding_params(self, stream: StreamType, encoding: VideoEncType,
                           width: int, height: int, bitrate: int):
        """
        Set video encoding parameters (0x21).
        
        Args:
            stream: Stream type (MAIN or SUB)
            encoding: H264 or H265
            width: Resolution width (1920, 1280)
            height: Resolution height (1080, 720)
            bitrate: Bitrate in Kbps
        """
        data = encode_set_encoding(stream, encoding, width, height, bitrate)
        self._conn.send_command(0x21, data)
    
    # ==================== System Commands ====================

    def get_ip_address(self) -> dict:
        """
        Get camera IP address configuration (0x81).
        
        Returns:
            Dict with keys: 'ip', 'mask', 'gateway'
        """
        response = self._conn.send_command(0x81)
        return parse_ip_address(response)
    
    def set_ip_address(self, ip: str, mask: str, gateway: str):
        """
        Set camera IP address configuration (0x82).
        
        Args:
            ip: IP address (e.g., "192.168.144.25")
            mask: Subnet mask (e.g., "255.255.255.0")
            gateway: Gateway address (e.g., "192.168.144.1")
        """
        data = encode_set_ip(ip, mask, gateway)
        self._conn.send_command(0x82, data)

    def reboot_camera(self):
        """Reboot camera system (0x80)."""
        data = b'\x01\x00'  # Camera reboot=1, Gimbal reset=0
        self._conn.send_command(0x80, data)
    
    def reboot_gimbal(self):
        """Reboot gimbal system (0x80)."""
        data = b'\x00\x01'  # Camera reboot=0, Gimbal reset=1
        self._conn.send_command(0x80, data)
    
    def zoom(self,zoom: float):
        """Zoom (0x0F)."""
        zoom = zoom * 10
        zoom = math.floor(zoom)
        tenth = int(zoom / 10)
        ones = int(zoom % 10)
        data = struct.pack('<B', tenth)
        data += struct.pack('<B', ones)
        self._conn.send_command(0x0F, data)
    # ==================== Context Manager ====================
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()
