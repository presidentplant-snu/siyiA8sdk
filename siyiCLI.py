#!/usr/bin/env python3
"""SIYI A8 Mini Camera CLI"""

import typer
import json
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.table import Table

from siyi import (
    SIYICamera, GimbalMode, CenterPosition, StreamType, VideoEncType
)

app = typer.Typer(name="siyi", help="SIYI A8 Mini Camera Control CLI", add_completion=False)
console = Console()

CONFIG_FILE = Path(__file__).parent / ".siyi_config.json"

def load_config():
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except:
            pass
    return {"ip": "192.168.144.25", "timeout": 1.0}

def save_config(config):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=2)

def get_camera():
    config = load_config()
    return SIYICamera(ip=config["ip"], timeout=config["timeout"])

@app.command()
def connect(
    ip: str = typer.Argument(..., help="Camera IP address"),
    timeout: float = typer.Option(1.0, "--timeout", "-t", help="Command timeout")
):
    """Set camera IP and test connection."""
    camera = SIYICamera(ip=ip, timeout=timeout)
    try:
        console.print(f"[cyan]Connecting to {ip}...[/cyan]")
        with camera:
            fw = camera.get_firmware_version()
            save_config({"ip": ip, "timeout": timeout})
            console.print(f"[green]✓ Connected![/green]")
            console.print(f"[cyan]Camera:[/cyan] {fw.camera}")
            console.print(f"\n[yellow]IP saved. All commands will use {ip}[/yellow]")
    except Exception as e:
        console.print(f"[bold red]✗ Failed:[/bold red] {e}")
        raise typer.Exit(1)

@app.command()
def config():
    """Show current configuration."""
    cfg = load_config()
    console.print(f"[cyan]IP:[/cyan]      {cfg['ip']}")
    console.print(f"[cyan]Timeout:[/cyan] {cfg['timeout']}s")
    console.print(f"\n[dim]{CONFIG_FILE}[/dim]")

@app.command()
def info():
    """Get camera information."""
    camera = get_camera()
    try:
        with camera:
            console.print("\n[bold cyan]Firmware[/bold cyan]")
            fw = camera.get_firmware_version()
            table = Table()
            table.add_column("Component", style="cyan")
            table.add_column("Version", style="green")
            table.add_row("Camera", fw.camera)
            table.add_row("Gimbal", fw.gimbal)
            table.add_row("Zoom", fw.zoom)
            console.print(table)
            
            console.print("\n[bold cyan]Hardware[/bold cyan]")
            hw = camera.get_hardware_id()
            table2 = Table()
            table2.add_column("Property", style="cyan")
            table2.add_column("Value", style="green")
            table2.add_row("Product", hw.product_name)
            table2.add_row("ID", f"0x{hw.product_id:02X}")
            console.print(table2)
            
            console.print("\n[bold cyan]Status[/bold cyan]")
            status = camera.get_status()
            table3 = Table()
            table3.add_column("Setting", style="cyan")
            table3.add_column("Value", style="green")
            table3.add_row("HDR", "✓" if status.hdr_enabled else "✗")
            table3.add_row("Recording", ["No", "Yes", "No SD", "Loss"][status.recording])
            table3.add_row("Mode", ["Lock", "Follow", "FPV"][status.gimbal_mode])
            console.print(table3)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(1)

@app.command()
def firmware():
    """Get firmware version."""
    camera = get_camera()
    try:
        with camera:
            fw = camera.get_firmware_version()
            console.print(f"[cyan]Camera:[/cyan] {fw.camera}")
            console.print(f"[cyan]Gimbal:[/cyan] {fw.gimbal}")
            console.print(f"[cyan]Zoom:[/cyan]   {fw.zoom}")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(1)

@app.command()
def status():
    """Get camera status."""
    camera = get_camera()
    try:
        with camera:
            s = camera.get_status()
            table = Table()
            table.add_column("Setting", style="cyan")
            table.add_column("Value", style="green")
            table.add_row("HDR", "Yes" if s.hdr_enabled else "No")
            table.add_row("Recording", ["No", "Yes", "No SD", "Loss"][s.recording])
            table.add_row("Mode", ["Lock", "Follow", "FPV"][s.gimbal_mode])
            table.add_row("Zoom Link", "Yes" if s.zoom_linkage else "No")
            console.print(table)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(1)

@app.command()
def rotate(
    yaw: int = typer.Argument(..., help="Yaw speed (-100 to 100)"),
    pitch: int = typer.Argument(..., help="Pitch speed (-100 to 100)")
):
    """Rotate gimbal."""
    if not (-100 <= yaw <= 100) or not (-100 <= pitch <= 100):
        console.print("[bold red]Error:[/bold red] Values must be -100 to 100")
        raise typer.Exit(1)
    camera = get_camera()
    try:
        with camera:
            camera.rotate(yaw, pitch)
            console.print(f"[green]✓[/green] Rotating: yaw={yaw}, pitch={pitch}")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(1)

@app.command()
def stop():
    """Stop gimbal rotation."""
    camera = get_camera()
    try:
        with camera:
            camera.stop_rotation()
            console.print("[green]✓[/green] Stopped")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(1)

@app.command()
def center(position: str = typer.Argument("center", help="center, down, center-yaw, down-pitch")):
    """Center gimbal."""
    pos_map = {
        "center": CenterPosition.CENTER,
        "down": CenterPosition.DOWN,
        "center-yaw": CenterPosition.CENTER_YAW,
        "down-pitch": CenterPosition.DOWN_PITCH
    }
    if position.lower() not in pos_map:
        console.print(f"[bold red]Error:[/bold red] Invalid position")
        raise typer.Exit(1)
    camera = get_camera()
    try:
        with camera:
            camera.center(pos_map[position.lower()])
            console.print(f"[green]✓[/green] Centered to {position}")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(1)

@app.command()
def attitude(
    yaw: Optional[float] = typer.Option(None, "--yaw", "-y", help="Yaw angle (-135 to 135)"),
    pitch: Optional[float] = typer.Option(None, "--pitch", "-p", help="Pitch angle (-90 to 25)")
):
    """Get or set gimbal attitude."""
    camera = get_camera()
    try:
        with camera:
            if yaw is not None and pitch is not None:
                if not (-135 <= yaw <= 135) or not (-90 <= pitch <= 25):
                    console.print("[bold red]Error:[/bold red] Out of range")
                    raise typer.Exit(1)
                att = camera.set_attitude(yaw, pitch)
                console.print(f"[green]✓[/green] Set: yaw={yaw}°, pitch={pitch}°")
            else:
                att = camera.get_attitude()
            table = Table(title="Gimbal Attitude")
            table.add_column("Axis", style="cyan")
            table.add_column("Angle (°)", style="green")
            table.add_column("Velocity (°/s)", style="yellow")
            table.add_row("Yaw", f"{att.yaw:.1f}", f"{att.yaw_velocity:.1f}")
            table.add_row("Pitch", f"{att.pitch:.1f}", f"{att.pitch_velocity:.1f}")
            table.add_row("Roll", f"{att.roll:.1f}", f"{att.roll_velocity:.1f}")
            console.print(table)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(1)

@app.command()
def mode(mode: Optional[str] = typer.Argument(None, help="lock, follow, fpv")):
    """Get or set gimbal mode."""
    camera = get_camera()
    try:
        with camera:
            if mode:
                mode_map = {"lock": GimbalMode.LOCK, "follow": GimbalMode.FOLLOW, "fpv": GimbalMode.FPV}
                if mode.lower() not in mode_map:
                    console.print(f"[bold red]Error:[/bold red] Invalid mode")
                    raise typer.Exit(1)
                camera.set_mode(mode_map[mode.lower()])
                console.print(f"[green]✓[/green] Mode set to {mode.upper()}")
            else:
                mode_id = camera.get_gimbal_mode()
                console.print(f"[cyan]Mode:[/cyan] {['LOCK', 'FOLLOW', 'FPV'][mode_id]}")
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(1)

@app.command()
def encoding(
    stream: str = typer.Argument("main", help="main, sub"),
    set_params: bool = typer.Option(False, "--set", "-s"),
    enc_type: Optional[str] = typer.Option(None, "--type", help="h264, h265"),
    width: Optional[int] = typer.Option(None, "--width", "-w"),
    height: Optional[int] = typer.Option(None, "--height", "-h"),
    bitrate: Optional[int] = typer.Option(None, "--bitrate", "-b")
):
    """Get or set encoding parameters."""
    stream_map = {"main": StreamType.MAIN, "sub": StreamType.SUB}
    if stream.lower() not in stream_map:
        console.print(f"[bold red]Error:[/bold red] Invalid stream")
        raise typer.Exit(1)
    camera = get_camera()
    try:
        with camera:
            if set_params:
                if not all([enc_type, width, height, bitrate]):
                    console.print("[bold red]Error:[/bold red] All params required")
                    raise typer.Exit(1)
                enc_map = {"h264": VideoEncType.H264, "h265": VideoEncType.H265}
                camera.set_encoding_params(stream_map[stream.lower()], enc_map[enc_type.lower()], width, height, bitrate)
                console.print(f"[green]✓[/green] Parameters set")
            params = camera.get_encoding_params(stream_map[stream.lower()])
            table = Table(title=f"{stream.upper()} Stream")
            table.add_column("Parameter", style="cyan")
            table.add_column("Value", style="green")
            table.add_row("Encoding", ["", "H.264", "H.265"][params.encoding_type])
            table.add_row("Resolution", f"{params.width}x{params.height}")
            table.add_row("Bitrate", f"{params.bitrate} Kbps")
            table.add_row("FPS", str(params.framerate))
            console.print(table)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(1)

@app.command()
def network(
    set_ip: Optional[str] = typer.Option(None, "--set-ip"),
    set_mask: Optional[str] = typer.Option(None, "--set-mask"),
    set_gateway: Optional[str] = typer.Option(None, "--set-gateway")
):
    """Get or set network configuration."""
    camera = get_camera()
    try:
        with camera:
            if set_ip and set_mask and set_gateway:
                camera.set_ip_address(set_ip, set_mask, set_gateway)
                console.print("[green]✓[/green] Network updated (reboot required)")
            elif any([set_ip, set_mask, set_gateway]):
                console.print("[bold red]Error:[/bold red] All params required")
                raise typer.Exit(1)
            cfg = camera.get_ip_address()
            table = Table(title="Network")
            table.add_column("Parameter", style="cyan")
            table.add_column("Value", style="green")
            table.add_row("IP", cfg['ip'])
            table.add_row("Mask", cfg['mask'])
            table.add_row("Gateway", cfg['gateway'])
            console.print(table)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(1)

@app.command()
def reboot(
    target: str = typer.Argument("camera", help="camera, gimbal"),
    yes: bool = typer.Option(False, "--yes", "-y")
):
    """Reboot camera or gimbal."""
    if not yes:
        if not typer.confirm(f"Reboot {target}?"):
            console.print("[yellow]Cancelled[/yellow]")
            raise typer.Abort()
    camera = get_camera()
    try:
        with camera:
            if target.lower() == "camera":
                camera.reboot_camera()
                console.print("[green]✓[/green] Camera rebooting...")
            elif target.lower() == "gimbal":
                camera.reboot_gimbal()
                console.print("[green]✓[/green] Gimbal rebooting...")
            else:
                console.print("[bold red]Error:[/bold red] Invalid target")
                raise typer.Exit(1)
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
        raise typer.Exit(1)

if __name__ == "__main__":
    app()
