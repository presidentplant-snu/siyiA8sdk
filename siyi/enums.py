"""Enums for SIYI A8 Mini Camera."""

from enum import IntEnum

class GimbalMode(IntEnum):
    """Gimbal motion modes."""
    LOCK = 0
    FOLLOW = 1
    FPV = 2


class CenterPosition(IntEnum):
    """One-key centering positions."""
    CENTER = 1
    DOWN = 2
    CENTER_YAW = 3
    DOWN_PITCH = 4




class MountingDirection(IntEnum):
    """Gimbal mounting direction."""
    RESERVED = 0
    NORMAL = 1
    INVERTED = 2


class VideoOutput(IntEnum):
    """Video output mode."""
    HDMI_ON_CVBS_OFF = 0
    HDMI_OFF_CVBS_ON = 1


class FunctionType(IntEnum):
    """Function types for 0x0C command."""
    PHOTO = 0
    HDR_TOGGLE = 1
    RECORD = 2
    LOCK_MODE = 3
    FOLLOW_MODE = 4
    FPV_MODE = 5
    HDMI_OUTPUT = 6
    CVBS_OUTPUT = 7
    DISABLE_HDMI_CVBS = 8
    TILT_DOWN = 9
    ZOOM_LINKAGE = 10


class FeedbackInfo(IntEnum):
    """Function feedback information types."""
    PHOTO_SUCCESS = 0
    PHOTO_FAILED = 1
    HDR_ON = 2
    HDR_OFF = 3
    RECORD_FAILED = 4
    RECORD_START = 5
    RECORD_STOP = 6


class VideoEncType(IntEnum):
    """Video encoding types."""
    H264 = 1
    H265 = 2


class StreamType(IntEnum):
    """Video stream types."""
    RECORDING = 0
    MAIN = 1
    SUB = 2
