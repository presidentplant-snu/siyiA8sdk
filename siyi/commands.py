import struct
from dataclasses import dataclass

@dataclass
class FirmwareVersion:
    """0x01 Request Firmware Version"""

    camera: str
    gimbal: str

    @staticmethod
    def from_bytes(data: bytes | None) -> FirmwareVersion:
        """Parse firmware version from response data."""
        if data is None or len(data) < 8:
            return FirmwareVersion("0.0.0", "0.0.0")
        
        camera_ver = struct.unpack('<I', data[0:4])[0]
        gimbal_ver = struct.unpack('<I', data[4:8])[0]
        
        # Format: 0x6E030203 -> v3.2.3 (ignore highest byte)
        def format_ver(v: int) -> str:
            return f"v{(v >> 16) & 0xFF}.{(v >> 8) & 0xFF}.{v & 0xFF}"
        
        return FirmwareVersion(
            format_ver(camera_ver),
            format_ver(gimbal_ver)
        )

@dataclass
class HardwareID:
    """0x02 Hardware ID information."""
    product_id: str
    product_name: str
    hw_id: bytes
    
    PRODUCT_IDS = {
        "6B": "ZR10",
        "73": "A8 Mini",
        "75": "A2 Mini",
        "78": "ZR30",
        "7A": "Quad-Spectrum"
    }
    
    @staticmethod
    def from_bytes(data: bytes | None) -> HardwareID:
        """Parse hardware ID from response data."""
        if data is None or len(data) < 12:
            raise ValueError("Invalid hardware ID data")

        product_id =  data[0:2].decode('ascii')

        product_name = HardwareID.PRODUCT_IDS.get(str(product_id), f"Unknown ({product_id})")
        hw_id = bytes(data[2:12])
        
        return HardwareID(product_id, product_name, hw_id)


@dataclass
class AttitudeData:
    """0x0D Gimbal attitude data."""
    yaw: float
    pitch: float
    roll: float
    yaw_velocity: float
    pitch_velocity: float
    roll_velocity: float
    
    @staticmethod
    def from_bytes(data: bytes | None ) -> AttitudeData:
        """Parse attitude data from response."""
        if data is None or len(data) < 12:
            raise ValueError("Invalid attitude data")
        
        yaw = struct.unpack('<h', data[0:2])[0] / 10.0
        pitch = struct.unpack('<h', data[2:4])[0] / 10.0
        roll = struct.unpack('<h', data[4:6])[0] / 10.0
        yaw_vel = struct.unpack('<h', data[6:8])[0] / 10.0
        pitch_vel = struct.unpack('<h', data[8:10])[0] / 10.0
        roll_vel = struct.unpack('<h', data[10:12])[0] / 10.0
        
        return AttitudeData(yaw, pitch, roll, yaw_vel, pitch_vel, roll_vel)

    @staticmethod
    def from_bytes_ack(data: bytes | None ) -> AttitudeData:
        """Parse attitude data from response."""
        if data is None or len(data) < 6:
            raise ValueError("Invalid attitude ack")
        
        yaw = struct.unpack('<h', data[0:2])[0] / 10.0
        pitch = struct.unpack('<h', data[2:4])[0] / 10.0
        roll = struct.unpack('<h', data[4:6])[0] / 10.0
        
        return AttitudeData(yaw, pitch, roll, float('nan'), float('nan'), float('nan'))

@dataclass
class CameraStatus:
    """0x0A Camera system status information."""
    hdr_enabled: bool
    recording: int  # 0=not recording, 1=recording, 2=no SD card, 3=data loss
    gimbal_mode: int  # 0=lock, 1=follow, 2=fpv
    mounting_direction: int  # 0=reserved, 1=normal, 2=inverted
    video_output: int  # 0=HDMI on/CVBS off, 1=HDMI off/CVBS on
    
    @staticmethod
    def from_bytes(data: bytes | None) -> CameraStatus:
        """Parse camera status from response."""
        if data is None or len(data) < 7:
            raise ValueError("Invalid status data")
        
        return CameraStatus(
            hdr_enabled=bool(data[1]),
            recording=data[3],
            gimbal_mode=data[4],
            mounting_direction=data[5],
            video_output=data[6],
        )


@dataclass  
class EncodingParams:
    """Camera encoding parameters."""
    stream_type: int
    encoding_type: int
    width: int
    height: int
    bitrate: int
    framerate: int
    
    @staticmethod
    def from_bytes(data: bytes | None) -> 'EncodingParams':
        """Parse encoding parameters from response."""
        if data is None or len(data) < 9:
            raise ValueError("Invalid encoding data")
        
        return EncodingParams(
            stream_type=data[0],
            encoding_type=data[1],
            width=struct.unpack('<H', data[2:4])[0],
            height=struct.unpack('<H', data[4:6])[0],
            bitrate=struct.unpack('<H', data[6:8])[0],
            framerate=data[8]
        )


def encode_gimbal_rotation(yaw: int, pitch: int) -> bytes:
    """Encode gimbal rotation command (0x07). Range: -100 to 100."""
    return struct.pack('<bb', yaw, pitch)

def encode_center(position: int = 1) -> bytes:
    """Encode one-key centering command (0x08)."""
    return struct.pack('<B', position)


def encode_function(func_type: int) -> bytes:
    """Encode function command (0x0C)."""
    return struct.pack('<B', func_type)

def encode_set_attitude(yaw: float, pitch: float) -> bytes:
    """Encode set attitude command (0x0E). Angles in degrees with 0.1 precision."""
    yaw_int = int(yaw * 10)
    pitch_int = int(pitch * 10)
    return struct.pack('<hh', yaw_int, pitch_int)

def encode_set_encoding(stream_type: int, enc_type: int, width: int, 
                        height: int, bitrate: int) -> bytes:
    """
    Encode set encoding parameters command (0x21).

    width/height is 1920x1080 or 1280x720 respectively.
    """
    data = struct.pack('<B', stream_type)
    data += struct.pack('<B', enc_type)
    data += struct.pack('<H', width)
    data += struct.pack('<H', height)
    data += struct.pack('<H', bitrate)
    data += struct.pack('<B', 0)  # Reserved
    return data


def encode_request_encoding(stream_type: int) -> bytes:
    """Encode request encoding parameters command (0x20)."""
    return struct.pack('<B', stream_type)



def encode_set_ip(ip: str, mask: str, gateway: str) -> bytes:
    """Encode set IP address command (0x82)."""
    def ip_to_int(ip_str: str) -> int:
        """Convert IP string to 32-bit integer."""
        parts = [int(p) for p in ip_str.split('.')]
        return (parts[0] << 24) | (parts[1] << 16) | (parts[2] << 8) | parts[3]
    
    data = struct.pack('<I', ip_to_int(ip))
    data += struct.pack('<I', ip_to_int(mask))
    data += struct.pack('<I', ip_to_int(gateway))
    return data


def parse_ip_address(data: bytes | None) -> dict:
    """Parse IP address response (0x81)."""
    if data is None or len(data) < 12:
        raise ValueError("Invalid IP address data")
    
    def int_to_ip(ip_int: int) -> str:
        """Convert 32-bit integer to IP string."""
        return f"{(ip_int >> 24) & 0xFF}.{(ip_int >> 16) & 0xFF}.{(ip_int >> 8) & 0xFF}.{ip_int & 0xFF}"
    
    ip = struct.unpack('<I', data[0:4])[0]
    mask = struct.unpack('<I', data[4:8])[0]
    gateway = struct.unpack('<I', data[8:12])[0]
    
    return {
        'ip': int_to_ip(ip),
        'mask': int_to_ip(mask),
        'gateway': int_to_ip(gateway)
    }

