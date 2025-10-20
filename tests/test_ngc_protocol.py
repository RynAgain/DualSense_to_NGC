"""
Unit tests for NGC protocol implementation.
"""

import pytest
from src.ngc_protocol import (
    NGCControllerState,
    NGCPollCommand,
    NGCProtocol,
    BIT_PERIOD_US,
    LOGIC_0_LOW_US,
    LOGIC_0_HIGH_US,
    LOGIC_1_LOW_US,
    LOGIC_1_HIGH_US
)


class TestNGCControllerState:
    """Tests for NGCControllerState class."""
    
    def test_default_state(self):
        """Test default controller state initialization."""
        state = NGCControllerState()
        assert state.button_a == False
        assert state.button_b == False
        assert state.stick_x == 128
        assert state.stick_y == 128
        assert state.trigger_l == 0
        assert state.trigger_r == 0
    
    def test_to_bytes_default(self):
        """Test conversion of default state to bytes."""
        state = NGCControllerState()
        data = state.to_bytes()
        
        assert len(data) == 8
        assert data[0] == 0x00  # No buttons pressed
        assert data[1] == 0x80  # Bit 7 always set
        assert data[2] == 128   # Stick X centered
        assert data[3] == 128   # Stick Y centered
        assert data[4] == 128   # C-stick X centered
        assert data[5] == 128   # C-stick Y centered
        assert data[6] == 0     # L trigger
        assert data[7] == 0     # R trigger
    
    def test_to_bytes_buttons(self):
        """Test button encoding."""
        state = NGCControllerState(
            button_a=True,
            button_b=True,
            button_start=True
        )
        data = state.to_bytes()
        
        # Byte 0: 0 0 0 0 Start Y X B A
        assert data[0] == 0b00010011  # Start, B, A
    
    def test_to_bytes_dpad(self):
        """Test D-pad encoding."""
        state = NGCControllerState(
            dpad_up=True,
            dpad_right=True
        )
        data = state.to_bytes()
        
        # Byte 1: 1 L R Z D-Up D-Down D-Right D-Left
        assert data[1] == 0b10001010  # Bit 7, D-Up, D-Right
    
    def test_to_bytes_analog(self):
        """Test analog value encoding."""
        state = NGCControllerState(
            stick_x=200,
            stick_y=50,
            trigger_l=255,
            trigger_r=128
        )
        data = state.to_bytes()
        
        assert data[2] == 200
        assert data[3] == 50
        assert data[6] == 255
        assert data[7] == 128
    
    def test_from_bytes(self):
        """Test parsing bytes to controller state."""
        data = bytes([
            0b00010011,  # Start, B, A
            0b10001010,  # D-Up, D-Right
            200, 50,     # Stick
            128, 128,    # C-stick
            255, 128     # Triggers
        ])
        
        state = NGCControllerState.from_bytes(data)
        
        assert state.button_a == True
        assert state.button_b == True
        assert state.button_start == True
        assert state.dpad_up == True
        assert state.dpad_right == True
        assert state.stick_x == 200
        assert state.stick_y == 50
        assert state.trigger_l == 255
        assert state.trigger_r == 128
    
    def test_round_trip(self):
        """Test that encoding and decoding preserves state."""
        original = NGCControllerState(
            button_a=True,
            button_x=True,
            dpad_left=True,
            stick_x=100,
            stick_y=200,
            cstick_x=50,
            cstick_y=150,
            trigger_l=64,
            trigger_r=192
        )
        
        data = original.to_bytes()
        decoded = NGCControllerState.from_bytes(data)
        
        assert decoded == original


class TestNGCPollCommand:
    """Tests for NGCPollCommand class."""
    
    def test_default_command(self):
        """Test default poll command."""
        cmd = NGCPollCommand()
        assert cmd.rumble == False
    
    def test_to_bits_no_rumble(self):
        """Test poll command encoding without rumble."""
        cmd = NGCPollCommand(rumble=False)
        bits = cmd.to_bits()
        
        assert len(bits) == 24
        # Should be 0x400300
        expected = [0, 1, 0, 0, 0, 0, 0, 0,  # 0x40
                   0, 0, 0, 0, 0, 0, 1, 1,  # 0x03
                   0, 0, 0, 0, 0, 0, 0, 0]  # 0x00
        assert bits == expected
    
    def test_to_bits_with_rumble(self):
        """Test poll command encoding with rumble."""
        cmd = NGCPollCommand(rumble=True)
        bits = cmd.to_bits()
        
        assert len(bits) == 24
        assert bits[-1] == 1  # Last bit should be 1
    
    def test_from_bits(self):
        """Test parsing poll command from bits."""
        bits = [0] * 23 + [1]  # Rumble on
        cmd = NGCPollCommand.from_bits(bits)
        
        assert cmd.rumble == True


class TestNGCProtocol:
    """Tests for NGCProtocol class."""
    
    def test_generate_bit_timings_zero(self):
        """Test timing generation for logic 0."""
        low, high = NGCProtocol.generate_bit_timings(False)
        
        assert low == LOGIC_0_LOW_US
        assert high == LOGIC_0_HIGH_US
        assert low + high == BIT_PERIOD_US
    
    def test_generate_bit_timings_one(self):
        """Test timing generation for logic 1."""
        low, high = NGCProtocol.generate_bit_timings(True)
        
        assert low == LOGIC_1_LOW_US
        assert high == LOGIC_1_HIGH_US
        assert low + high == BIT_PERIOD_US
    
    def test_bytes_to_bits(self):
        """Test byte to bit conversion."""
        data = bytes([0b10101010, 0b11110000])
        bits = NGCProtocol.bytes_to_bits(data)
        
        expected = [1, 0, 1, 0, 1, 0, 1, 0,  # 0xAA
                   1, 1, 1, 1, 0, 0, 0, 0]  # 0xF0
        assert bits == expected
    
    def test_calculate_transmission_time(self):
        """Test transmission time calculation."""
        # 64 bits for controller response
        time_us = NGCProtocol.calculate_transmission_time(64)
        
        # Should be 64 * 4µs + stop bit
        expected = 64 * BIT_PERIOD_US + 2.0
        assert time_us == expected
    
    def test_validate_timing_within_tolerance(self):
        """Test timing validation within tolerance."""
        assert NGCProtocol.validate_timing(4.0, 4.0, 0.5) == True
        assert NGCProtocol.validate_timing(4.3, 4.0, 0.5) == True
        assert NGCProtocol.validate_timing(3.7, 4.0, 0.5) == True
    
    def test_validate_timing_outside_tolerance(self):
        """Test timing validation outside tolerance."""
        assert NGCProtocol.validate_timing(5.0, 4.0, 0.5) == False
        assert NGCProtocol.validate_timing(3.0, 4.0, 0.5) == False


class TestIntegration:
    """Integration tests for complete protocol flow."""
    
    def test_complete_response_packet(self):
        """Test creating a complete response packet."""
        from src.ngc_protocol import create_response_packet
        
        state = NGCControllerState(
            button_a=True,
            stick_x=200,
            stick_y=100
        )
        
        timings = create_response_packet(state)
        
        # Should have 64 bits + stop bit
        assert len(timings) == 65
        
        # Each timing should be a tuple of (low_us, high_us)
        for low, high in timings[:-1]:  # Exclude stop bit
            assert low + high == BIT_PERIOD_US
        
        # Stop bit should have 0 low time
        assert timings[-1][0] == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])