# SIYI A8 Mini Camera SDK & CLI

Python SDK and CLI for controlling SIYI A8 Mini cameras via UDP.

## Installation

```bash
pip install -r requirements.txt
```

## Quick Start

### 1. Connect to Camera

```bash
# Set camera IP and test connection (saves config for future use)
python siyi_cli.py connect 192.168.144.25
```

### 2. Basic Commands

```bash
# Get camera information
python siyi_cli.py info
python siyi_cli.py firmware
python siyi_cli.py status

# Control gimbal
python siyi_cli.py rotate 50 30      # yaw=50, pitch=30
python siyi_cli.py stop
python siyi_cli.py center
python siyi_cli.py attitude          # Get current position
python siyi_cli.py attitude --yaw 45 --pitch -30  # Set position

# Gimbal modes
python siyi_cli.py mode              # Get current mode
python siyi_cli.py mode follow       # Set to follow mode

# Video encoding
python siyi_cli.py encoding main

# Network
python siyi_cli.py network

# Reboot
python siyi_cli.py reboot camera --yes
```

### 3. Using the SDK

```python
from siyi import SIYICamera, GimbalMode

with SIYICamera(ip="192.168.144.25") as camera:
    # Get firmware
    fw = camera.get_firmware_version()
    print(f"Camera: {fw.camera}")
    
    # Control gimbal
    camera.set_mode(GimbalMode.FOLLOW)
    camera.rotate(yaw=50, pitch=30)
    
    # Get attitude
    attitude = camera.get_attitude()
    print(f"Yaw: {attitude.yaw}°, Pitch: {attitude.pitch}°")
```

## CLI Commands

### Connection
- `connect <ip>` - Set camera IP and test connection

### Info
- `config` - Show current configuration  
- `info` - Get all camera information
- `firmware` - Get firmware versions
- `status` - Get camera status

### Gimbal Control
- `rotate <yaw> <pitch>` - Rotate gimbal (-100 to 100)
- `stop` - Stop rotation
- `center [position]` - Center gimbal (center, down, center-yaw, down-pitch)
- `attitude [--yaw Y --pitch P]` - Get or set attitude
- `mode [mode]` - Get or set mode (lock, follow, fpv)

### Video & Network
- `encoding <stream>` - Get or set encoding (main, sub)
- `network` - Get or set network config

### System
- `reboot <target>` - Reboot camera or gimbal

## Configuration

The CLI saves your camera IP to `~/.siyi_config.json` after running `connect`. All subsequent commands use this saved IP automatically.

```bash
# First time - set IP
python siyi_cli.py connect 192.168.144.25

# All future commands use the saved IP
python siyi_cli.py firmware
python siyi_cli.py rotate 50 30

# Check current config
python siyi_cli.py config
```

## License

MIT

## Author

PresidentPlant
