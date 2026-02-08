"""UDP connection handler for SIYI A8 Mini."""

import socket
import time
from typing import Optional
from .protocol import SIYIProtocol

class UDPConnection:
    """UDP Connection to SIYI A8 Mini Camera"""

    DEFAULT_IP = "192.168.144.25"
    DEFAULT_TIMEOUT =  1.0
    RX_BUFFER_SIZE = 1024
    MAX_RETRIES = 3

    def __init__(self, ip:str = DEFAULT_IP, timeout:float = DEFAULT_TIMEOUT) -> None:
        """
        Initialize UDP Connection

        Args:
            ip: Camera IP Address
            timeout: Socket timeout (s)
        """

        self.ip = ip
        self.port = 37260
        self.timeout = timeout

        self._socket: Optional[socket.socket] = None
        self._protocol = SIYIProtocol()
        self._connected = False

    def connect(self):
        """
        Establish UDP Connection
        """
        try:
            self._socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self._socket.settimeout(self.timeout)
            self._connected = True
        except Exception as e:
            raise ConnectionError(f"Failed to create socket: {e}")

    def disconnect(self):
        """
        Close UDP Connection
        """
        if self._socket:
            self._socket.close()
            self._socket = None
        self._connected = False

    def is_connected(self) -> bool:
        return self._connected

    def send_command(self, cmd_id: int, data: bytes | None = None, need_ack: bool= True,
                     retries: int = MAX_RETRIES) -> Optional[bytes]:
        """
        Send command and receive response

        Args:
            cmd_id: Command ID
            data: Command Data Payload
            need_ack: Whether current data needs an ACK (default True)
            retries: Number of retries for getting ACK

        Returns:
            Response data (if applicable)

        Raises:
            ConnectionError: If not connected
            TimeoutError: If no response received
        """

        if not self._connected or self._socket is None:
            raise ConnectionError("Not connected")

        frame = self._protocol.encode_frame(cmd_id=cmd_id, data=data, need_ack=need_ack)

        last_error = None

        for attempt in range(retries):
            try:
                self._socket.sendto(frame, (self.ip, self.port))

                if not need_ack:
                    return None
                
                response_data, _ = self._socket.recvfrom(self.RX_BUFFER_SIZE)

                resp_cmd_id, _, resp_data, ctrl = self._protocol.decode_frame(response_data)

                # ACK Flag is 2nd bit of ctrl
                if ctrl == 2 and resp_cmd_id == cmd_id:
                    return resp_data

            except socket.timeout:
                last_error = TimeoutError(f"Timeout waiting for response (attempt {attempt + 1}/{retries})")
                if attempt < retries - 1:
                    time.sleep(0.1)  # Brief delay before retry
                continue
            except Exception as e:
                last_error = ConnectionError(f"Send/receive error: {e}")
                if attempt < retries - 1:
                    time.sleep(0.1)
                continue

        if last_error:
            raise last_error 

        raise TimeoutError("No Response Received")

    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()


        
