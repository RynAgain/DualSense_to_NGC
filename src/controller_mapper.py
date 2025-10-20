"""
Controller Input Mapping

This module handles mapping between DualSense controller inputs and NGC controller format.
Supports configurable button mappings and analog stick calibration.
"""

from dataclasses import dataclass, field
from typing import Dict, Tuple, Optional
import json
from pathlib import Path

from ngc_protocol import NGCControllerState


@dataclass
class DualSenseState:
    """
    Represents the current state of a DualSense controller.
    
    Button states are boolean, analog values are floats (-1.0 to 1.0 for sticks,
    0.0 to 1.0 for triggers).
    """
    # Face buttons
    button_cross: bool = False      # X button
    button_circle: bool = False     # O button
    button_square: bool = False     # □ button
    button_triangle: bool = False   # △ button
    
    # Shoulder buttons
    button_l1: bool = False
    button_r1: bool = False
    button_l2: bool = False  # Digital press
    button_r2: bool = False  # Digital press
    
    # Stick buttons
    button_l3: bool = False  # Left stick click
    button_r3: bool = False  # Right stick click
    
    # Menu buttons
    button_create: bool = False  # Create button (left)
    button_options: bool = False  # Options button (right)
    button_ps: bool = False  # PlayStation button
    button_touchpad: bool = False  # Touchpad click
    
    # D-pad
    dpad_up: bool = False
    dpad_down: bool = False
    dpad_left: bool = False
    dpad_right: bool = False
    
    # Analog sticks (-1.0 to 1.0, center = 0.0)
    left_stick_x: float = 0.0
    left_stick_y: float = 0.0
    right_stick_x: float = 0.0
    right_stick_y: float = 0.0
    
    # Analog triggers (0.0 to 1.0)
    trigger_l2: float = 0.0
    trigger_r2: float = 0.0
    
    # Gyroscope (optional, for future features)
    gyro_x: float = 0.0
    gyro_y: float = 0.0
    gyro_z: float = 0.0
    
    # Accelerometer (optional, for future features)
    accel_x: float = 0.0
    accel_y: float = 0.0
    accel_z: float = 0.0


@dataclass
class MappingConfig:
    """
    Configuration for button and analog mappings.
    
    This allows customizable control schemes for different games or preferences.
    """
    # Button mappings (DualSense button name -> NGC button name)
    button_map: Dict[str, str] = field(default_factory=lambda: {
        'button_cross': 'button_a',
        'button_circle': 'button_b',
        'button_square': 'button_x',
        'button_triangle': 'button_y',
        'button_l1': 'button_l',
        'button_r1': 'button_r',
        'button_l3': 'button_z',
        'button_options': 'button_start',
    })
    
    # Analog stick mappings
    main_stick_source: str = 'left_stick'  # 'left_stick' or 'right_stick'
    c_stick_source: str = 'right_stick'  # 'left_stick' or 'right_stick'
    
    # Trigger mappings
    l_trigger_source: str = 'trigger_l2'  # 'trigger_l2' or 'button_l2'
    r_trigger_source: str = 'trigger_r2'  # 'trigger_r2' or 'button_r2'
    
    # Deadzone settings (0.0 to 1.0)
    stick_deadzone: float = 0.1
    trigger_deadzone: float = 0.05
    
    # Sensitivity multipliers (0.5 to 2.0)
    stick_sensitivity: float = 1.0
    trigger_sensitivity: float = 1.0
    
    # Invert axes
    invert_left_y: bool = False
    invert_right_y: bool = False
    
    def save(self, filepath: Path) -> None:
        """Save configuration to JSON file."""
        with open(filepath, 'w') as f:
            json.dump({
                'button_map': self.button_map,
                'main_stick_source': self.main_stick_source,
                'c_stick_source': self.c_stick_source,
                'l_trigger_source': self.l_trigger_source,
                'r_trigger_source': self.r_trigger_source,
                'stick_deadzone': self.stick_deadzone,
                'trigger_deadzone': self.trigger_deadzone,
                'stick_sensitivity': self.stick_sensitivity,
                'trigger_sensitivity': self.trigger_sensitivity,
                'invert_left_y': self.invert_left_y,
                'invert_right_y': self.invert_right_y,
            }, f, indent=2)
    
    @classmethod
    def load(cls, filepath: Path) -> 'MappingConfig':
        """Load configuration from JSON file."""
        with open(filepath, 'r') as f:
            data = json.load(f)
        return cls(**data)


class ControllerMapper:
    """
    Maps DualSense controller inputs to NGC controller format.
    
    Handles button mapping, analog conversion, deadzone application,
    and sensitivity adjustments.
    """
    
    def __init__(self, config: Optional[MappingConfig] = None):
        """
        Initialize mapper with optional configuration.
        
        Args:
            config: Mapping configuration (uses defaults if None)
        """
        self.config = config or MappingConfig()
    
    def apply_deadzone(self, value: float, deadzone: float) -> float:
        """
        Apply deadzone to analog input.
        
        Args:
            value: Input value (-1.0 to 1.0 or 0.0 to 1.0)
            deadzone: Deadzone threshold
            
        Returns:
            float: Value with deadzone applied
        """
        if abs(value) < deadzone:
            return 0.0
        
        # Scale remaining range to full output
        sign = 1.0 if value > 0 else -1.0
        scaled = (abs(value) - deadzone) / (1.0 - deadzone)
        return sign * scaled
    
    def apply_sensitivity(self, value: float, sensitivity: float) -> float:
        """
        Apply sensitivity multiplier to analog input.
        
        Args:
            value: Input value (-1.0 to 1.0)
            sensitivity: Sensitivity multiplier
            
        Returns:
            float: Value with sensitivity applied, clamped to [-1.0, 1.0]
        """
        result = value * sensitivity
        return max(-1.0, min(1.0, result))
    
    def convert_stick_to_ngc(self, x: float, y: float, invert_y: bool = False) -> Tuple[int, int]:
        """
        Convert stick values from DualSense format to NGC format.
        
        Args:
            x: X-axis value (-1.0 to 1.0)
            y: Y-axis value (-1.0 to 1.0)
            invert_y: Whether to invert Y-axis
            
        Returns:
            Tuple[int, int]: (x, y) in NGC format (0-255, center=128)
        """
        # Apply deadzone
        x = self.apply_deadzone(x, self.config.stick_deadzone)
        y = self.apply_deadzone(y, self.config.stick_deadzone)
        
        # Apply sensitivity
        x = self.apply_sensitivity(x, self.config.stick_sensitivity)
        y = self.apply_sensitivity(y, self.config.stick_sensitivity)
        
        # Invert Y if needed
        if invert_y:
            y = -y
        
        # Convert from [-1.0, 1.0] to [0, 255] with center at 128
        ngc_x = int((x + 1.0) * 127.5)
        ngc_y = int((y + 1.0) * 127.5)
        
        # Clamp to valid range
        ngc_x = max(0, min(255, ngc_x))
        ngc_y = max(0, min(255, ngc_y))
        
        return (ngc_x, ngc_y)
    
    def convert_trigger_to_ngc(self, value: float) -> int:
        """
        Convert trigger value from DualSense format to NGC format.
        
        Args:
            value: Trigger value (0.0 to 1.0)
            
        Returns:
            int: Trigger value in NGC format (0-255)
        """
        # Apply deadzone
        value = self.apply_deadzone(value, self.config.trigger_deadzone)
        
        # Apply sensitivity
        value = self.apply_sensitivity(value, self.config.trigger_sensitivity)
        
        # Convert from [0.0, 1.0] to [0, 255]
        ngc_value = int(value * 255)
        
        # Clamp to valid range
        return max(0, min(255, ngc_value))
    
    def map(self, dualsense: DualSenseState) -> NGCControllerState:
        """
        Map DualSense controller state to NGC controller state.
        
        Args:
            dualsense: Current DualSense controller state
            
        Returns:
            NGCControllerState: Mapped NGC controller state
        """
        ngc = NGCControllerState()
        
        # Map buttons according to configuration
        for ds_button, ngc_button in self.config.button_map.items():
            if hasattr(dualsense, ds_button) and hasattr(ngc, ngc_button):
                setattr(ngc, ngc_button, getattr(dualsense, ds_button))
        
        # Map D-pad (direct mapping)
        ngc.dpad_up = dualsense.dpad_up
        ngc.dpad_down = dualsense.dpad_down
        ngc.dpad_left = dualsense.dpad_left
        ngc.dpad_right = dualsense.dpad_right
        
        # Map main stick
        if self.config.main_stick_source == 'left_stick':
            ngc.stick_x, ngc.stick_y = self.convert_stick_to_ngc(
                dualsense.left_stick_x,
                dualsense.left_stick_y,
                self.config.invert_left_y
            )
        else:
            ngc.stick_x, ngc.stick_y = self.convert_stick_to_ngc(
                dualsense.right_stick_x,
                dualsense.right_stick_y,
                self.config.invert_right_y
            )
        
        # Map C-stick
        if self.config.c_stick_source == 'right_stick':
            ngc.cstick_x, ngc.cstick_y = self.convert_stick_to_ngc(
                dualsense.right_stick_x,
                dualsense.right_stick_y,
                self.config.invert_right_y
            )
        else:
            ngc.cstick_x, ngc.cstick_y = self.convert_stick_to_ngc(
                dualsense.left_stick_x,
                dualsense.left_stick_y,
                self.config.invert_left_y
            )
        
        # Map triggers
        if self.config.l_trigger_source == 'trigger_l2':
            ngc.trigger_l = self.convert_trigger_to_ngc(dualsense.trigger_l2)
        elif self.config.l_trigger_source == 'button_l2':
            ngc.trigger_l = 255 if dualsense.button_l2 else 0
        
        if self.config.r_trigger_source == 'trigger_r2':
            ngc.trigger_r = self.convert_trigger_to_ngc(dualsense.trigger_r2)
        elif self.config.r_trigger_source == 'button_r2':
            ngc.trigger_r = 255 if dualsense.button_r2 else 0
        
        return ngc


if __name__ == "__main__":
    # Example usage
    print("Controller Mapper Module")
    print("=" * 50)
    
    # Create test DualSense state
    ds_state = DualSenseState(
        button_cross=True,
        button_circle=False,
        left_stick_x=0.5,
        left_stick_y=-0.3,
        right_stick_x=0.0,
        right_stick_y=0.8,
        trigger_l2=0.7,
        trigger_r2=0.0
    )
    
    print("\nDualSense State:")
    print(f"  Cross: {ds_state.button_cross}, Circle: {ds_state.button_circle}")
    print(f"  Left Stick: ({ds_state.left_stick_x:.2f}, {ds_state.left_stick_y:.2f})")
    print(f"  Right Stick: ({ds_state.right_stick_x:.2f}, {ds_state.right_stick_y:.2f})")
    print(f"  L2: {ds_state.trigger_l2:.2f}, R2: {ds_state.trigger_r2:.2f}")
    
    # Create mapper and map to NGC
    mapper = ControllerMapper()
    ngc_state = mapper.map(ds_state)
    
    print("\nMapped NGC State:")
    print(f"  A: {ngc_state.button_a}, B: {ngc_state.button_b}")
    print(f"  Main Stick: ({ngc_state.stick_x}, {ngc_state.stick_y})")
    print(f"  C-Stick: ({ngc_state.cstick_x}, {ngc_state.cstick_y})")
    print(f"  L Trigger: {ngc_state.trigger_l}, R Trigger: {ngc_state.trigger_r}")
    
    # Test configuration save/load
    config = MappingConfig()
    config_path = Path("config/default_mapping.json")
    config_path.parent.mkdir(exist_ok=True)
    config.save(config_path)
    print(f"\nConfiguration saved to {config_path}")