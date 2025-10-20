"""
NGC (GameCube) Controller Protocol Implementation

This module implements the GameCube controller protocol for signal generation
and parsing. It handles the precise timing requirements for bit-level communication.

Protocol Specifications:
- Bit rate: ~4µs per bit
- Logic 0: 3µs LOW, 1µs HIGH
- Logic 1: 1µs LOW, 3µs HIGH
- Stop bit: Single HIGH pulse
- Polling interval: ~6ms (game-dependent)

References:
- https://os.mbed.com/users/christopherjwang/code/gamecube_controller/wiki/Homepage
"""

from dataclasses import dataclass
from typing import List, Tuple
import time


# Timing constants (in microseconds)
BIT_PERIOD_US = 4.0
LOGIC_0_LOW_US = 3.0
LOGIC_0_HIGH_US = 1.0
LOGIC_1_LOW_US = 1.0
LOGIC_1_HIGH_US = 3.0
STOP_BIT_US = 2.0
POLL_INTERVAL_MS = 6.0


@dataclass
class NGCControllerState:
    """
    Represents the complete state of an NGC controller.
    
    This matches the 64-bit (8-byte) response format sent to the console.
    """
    # Byte 0: 0 0 0 0 Start Y X B A
    button_a: bool = False
    button_b: bool = False
    button_x: bool = False
    button_y: bool = False
    button_start: bool = False
    
    # Byte 1: 1 L R Z D-Up D-Down D-Right D-Left
    button_l: bool = False
    button_r: bool = False
    button_z: bool = False
    dpad_up: bool = False
    dpad_down: bool = False
    dpad_right: bool = False
    dpad_left: bool = False
    
    # Bytes 2-7: Analog values (0-255)
    stick_x: int = 128  # Main stick X (center = 128)
    stick_y: int = 128  # Main stick Y (center = 128)
    cstick_x: int = 128  # C-stick X (center = 128)
    cstick_y: int = 128  # C-stick Y (center = 128)
    trigger_l: int = 0  # Left analog trigger (0-255)
    trigger_r: int = 0  # Right analog trigger (0-255)
    
    def to_bytes(self) -> bytes:
        """
        Convert controller state to 8-byte NGC protocol format.
        
        Returns:
            bytes: 8-byte array representing the controller state
        """
        # Byte 0: 0 0 0 0 Start Y X B A
        byte0 = (
            (self.button_a << 0) |
            (self.button_b << 1) |
            (self.button_x << 2) |
            (self.button_y << 3) |
            (self.button_start << 4)
        )
        
        # Byte 1: 1 L R Z D-Up D-Down D-Right D-Left
        byte1 = (
            (self.dpad_left << 0) |
            (self.dpad_right << 1) |
            (self.dpad_down << 2) |
            (self.dpad_up << 3) |
            (self.button_z << 4) |
            (self.button_r << 5) |
            (self.button_l << 6) |
            (1 << 7)  # Always 1
        )
        
        # Bytes 2-7: Analog values
        return bytes([
            byte0,
            byte1,
            self.stick_x & 0xFF,
            self.stick_y & 0xFF,
            self.cstick_x & 0xFF,
            self.cstick_y & 0xFF,
            self.trigger_l & 0xFF,
            self.trigger_r & 0xFF
        ])
    
    @classmethod
    def from_bytes(cls, data: bytes) -> 'NGCControllerState':
        """
        Parse 8-byte NGC protocol format into controller state.
        
        Args:
            data: 8-byte array in NGC protocol format
            
        Returns:
            NGCControllerState: Parsed controller state
        """
        if len(data) != 8:
            raise ValueError(f"Expected 8 bytes, got {len(data)}")
        
        return cls(
            button_a=(data[0] & 0x01) != 0,
            button_b=(data[0] & 0x02) != 0,
            button_x=(data[0] & 0x04) != 0,
            button_y=(data[0] & 0x08) != 0,
            button_start=(data[0] & 0x10) != 0,
            dpad_left=(data[1] & 0x01) != 0,
            dpad_right=(data[1] & 0x02) != 0,
            dpad_down=(data[1] & 0x04) != 0,
            dpad_up=(data[1] & 0x08) != 0,
            button_z=(data[1] & 0x10) != 0,
            button_r=(data[1] & 0x20) != 0,
            button_l=(data[1] & 0x40) != 0,
            stick_x=data[2],
            stick_y=data[3],
            cstick_x=data[4],
            cstick_y=data[5],
            trigger_l=data[6],
            trigger_r=data[7]
        )


@dataclass
class NGCPollCommand:
    """
    Represents a poll command from the console to the controller.
    
    Format: 24 bits = 0x400300 | rumble_bit
    """
    rumble: bool = False
    
    def to_bits(self) -> List[bool]:
        """
        Convert poll command to 24-bit array.
        
        Returns:
            List[bool]: 24 bits representing the poll command
        """
        # Standard poll command: 0100 0000 0000 0011 0000 000R
        command = 0x400300 | (1 if self.rumble else 0)
        return [(command >> (23 - i)) & 1 for i in range(24)]
    
    @classmethod
    def from_bits(cls, bits: List[bool]) -> 'NGCPollCommand':
        """
        Parse 24-bit poll command.
        
        Args:
            bits: 24-bit array
            
        Returns:
            NGCPollCommand: Parsed poll command
        """
        if len(bits) != 24:
            raise ValueError(f"Expected 24 bits, got {len(bits)}")
        
        # Extract rumble bit (last bit)
        rumble = bits[23]
        return cls(rumble=rumble)


class NGCProtocol:
    """
    Handles NGC protocol signal generation and timing.
    
    This class provides methods to generate the precise timing sequences
    required for NGC controller communication.
    """
    
    @staticmethod
    def generate_bit_timings(bit_value: bool) -> Tuple[float, float]:
        """
        Generate timing values for a single bit.
        
        Args:
            bit_value: True for logic 1, False for logic 0
            
        Returns:
            Tuple[float, float]: (low_duration_us, high_duration_us)
        """
        if bit_value:
            return (LOGIC_1_LOW_US, LOGIC_1_HIGH_US)
        else:
            return (LOGIC_0_LOW_US, LOGIC_0_HIGH_US)
    
    @staticmethod
    def bits_to_timings(bits: List[bool]) -> List[Tuple[float, float]]:
        """
        Convert a list of bits to timing sequences.
        
        Args:
            bits: List of boolean values representing bits
            
        Returns:
            List[Tuple[float, float]]: List of (low_us, high_us) tuples
        """
        return [NGCProtocol.generate_bit_timings(bit) for bit in bits]
    
    @staticmethod
    def bytes_to_bits(data: bytes) -> List[bool]:
        """
        Convert bytes to list of bits (MSB first).
        
        Args:
            data: Byte array to convert
            
        Returns:
            List[bool]: List of bits
        """
        bits = []
        for byte in data:
            for i in range(7, -1, -1):
                bits.append((byte >> i) & 1)
        return bits
    
    @staticmethod
    def calculate_transmission_time(num_bits: int) -> float:
        """
        Calculate total transmission time for a given number of bits.
        
        Args:
            num_bits: Number of bits to transmit
            
        Returns:
            float: Total time in microseconds
        """
        return num_bits * BIT_PERIOD_US + STOP_BIT_US
    
    @staticmethod
    def validate_timing(measured_us: float, expected_us: float, tolerance_us: float = 0.5) -> bool:
        """
        Validate if measured timing is within acceptable tolerance.
        
        Args:
            measured_us: Measured time in microseconds
            expected_us: Expected time in microseconds
            tolerance_us: Acceptable deviation in microseconds
            
        Returns:
            bool: True if timing is valid
        """
        return abs(measured_us - expected_us) <= tolerance_us


def create_response_packet(state: NGCControllerState) -> List[Tuple[float, float]]:
    """
    Create a complete NGC response packet with timing information.
    
    Args:
        state: Controller state to encode
        
    Returns:
        List[Tuple[float, float]]: List of (low_us, high_us) timing pairs
    """
    # Convert state to bytes
    data = state.to_bytes()
    
    # Convert bytes to bits
    bits = NGCProtocol.bytes_to_bits(data)
    
    # Generate timing sequences
    timings = NGCProtocol.bits_to_timings(bits)
    
    # Add stop bit
    timings.append((0, STOP_BIT_US))
    
    return timings


if __name__ == "__main__":
    # Example usage and testing
    print("NGC Protocol Module")
    print("=" * 50)
    
    # Create a test controller state
    state = NGCControllerState(
        button_a=True,
        button_b=False,
        stick_x=200,
        stick_y=100,
        trigger_l=128
    )
    
    print("\nController State:")
    print(f"  A: {state.button_a}, B: {state.button_b}")
    print(f"  Stick: ({state.stick_x}, {state.stick_y})")
    print(f"  L Trigger: {state.trigger_l}")
    
    # Convert to bytes
    data = state.to_bytes()
    print(f"\nEncoded bytes: {data.hex()}")
    
    # Calculate transmission time
    bits = NGCProtocol.bytes_to_bits(data)
    tx_time = NGCProtocol.calculate_transmission_time(len(bits))
    print(f"Transmission time: {tx_time:.2f} µs ({tx_time/1000:.3f} ms)")
    
    # Test round-trip conversion
    decoded_state = NGCControllerState.from_bytes(data)
    print(f"\nRound-trip test: {'PASS' if decoded_state == state else 'FAIL'}")