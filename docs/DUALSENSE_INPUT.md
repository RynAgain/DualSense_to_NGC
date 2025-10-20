# DualSense Controller Input Capture

This document covers how to capture input from a DualSense (PS5) controller on different platforms and integrate it with the NGC adapter.

## Overview

The DualSense controller can be connected via:
- **USB** - Most reliable, lowest latency (~1-4ms)
- **Bluetooth** - Wireless convenience, slightly higher latency (~4-8ms)

## Platform-Specific Approaches

### Windows

#### Option 1: Pygame (Recommended for Prototype)
Pygame provides cross-platform controller support with simple API.

**Pros:**
- Easy to use
- Cross-platform
- Already in our dependencies
- Good for prototyping

**Cons:**
- Generic controller interface (no DualSense-specific features)
- Polling-based (not event-driven)

**Example:**
```python
import pygame

pygame.init()
pygame.joystick.init()

# Get first controller
joystick = pygame.joystick.Joystick(0)
joystick.init()

print(f"Controller: {joystick.get_name()}")
print(f"Axes: {joystick.get_numaxes()}")
print(f"Buttons: {joystick.get_numbuttons()}")

# Main loop
while True:
    pygame.event.pump()
    
    # Read buttons (0-based index)
    button_cross = joystick.get_button(0)
    button_circle = joystick.get_button(1)
    button_square = joystick.get_button(2)
    button_triangle = joystick.get_button(3)
    
    # Read axes (-1.0 to 1.0)
    left_x = joystick.get_axis(0)
    left_y = joystick.get_axis(1)
    right_x = joystick.get_axis(2)
    right_y = joystick.get_axis(3)
    
    # Read triggers (0.0 to 1.0, may be axes 4 and 5)
    l2 = joystick.get_axis(4)
    r2 = joystick.get_axis(5)
```

#### Option 2: pydualsense (DualSense-Specific)
Direct access to DualSense features including haptics, adaptive triggers, and LEDs.

**Pros:**
- Full DualSense feature access
- Haptic feedback support
- LED control
- Adaptive trigger control

**Cons:**
- Windows/Linux only (no macOS)
- More complex API
- USB connection required for full features

**Installation:**
```bash
pip install pydualsense
```

**Example:**
```python
from pydualsense import pydualsense

# Initialize
ds = pydualsense()
ds.init()

print(f"Battery: {ds.battery}")

# Read state
while True:
    # Buttons
    cross = ds.state.cross
    circle = ds.state.circle
    square = ds.state.square
    triangle = ds.state.triangle
    
    # Sticks (0-255, center=128)
    left_x = ds.state.LX
    left_y = ds.state.LY
    right_x = ds.state.RX
    right_y = ds.state.RY
    
    # Triggers (0-255)
    l2 = ds.state.L2
    r2 = ds.state.R2
    
    # Set LED color (optional)
    ds.setLightbar(255, 0, 0)  # Red
    
    # Trigger haptics (optional)
    ds.triggerL(255)  # Full resistance
```

#### Option 3: inputs Library
Cross-platform controller library with event-driven API.

**Pros:**
- Event-driven (efficient)
- Cross-platform
- Simple API

**Cons:**
- No DualSense-specific features
- May require additional setup on Linux

**Installation:**
```bash
pip install inputs
```

**Example:**
```python
from inputs import get_gamepad

while True:
    events = get_gamepad()
    for event in events:
        print(event.ev_type, event.code, event.state)
        
        if event.code == 'BTN_SOUTH':  # Cross/A button
            print(f"Cross button: {event.state}")
        elif event.code == 'ABS_X':  # Left stick X
            print(f"Left X: {event.state}")
```

### Linux

#### Option 1: evdev (Native Linux)
Direct access to Linux input devices.

**Pros:**
- Low-level access
- Very low latency
- Native Linux support

**Cons:**
- Linux only
- Requires permissions setup
- More complex API

**Installation:**
```bash
pip install evdev
```

**Setup udev rules** (required for non-root access):
```bash
# Create udev rule
sudo nano /etc/udev/rules.d/99-dualsense.rules

# Add this line:
KERNEL=="event*", ATTRS{name}=="Wireless Controller", MODE="0666"

# Reload rules
sudo udevadm control --reload-rules
sudo udevadm trigger
```

**Example:**
```python
from evdev import InputDevice, categorize, ecodes

# Find DualSense device
device = InputDevice('/dev/input/event0')  # Adjust path
print(device.name)

for event in device.read_loop():
    if event.type == ecodes.EV_KEY:
        # Button event
        print(f"Button {event.code}: {event.value}")
    elif event.type == ecodes.EV_ABS:
        # Axis event
        print(f"Axis {event.code}: {event.value}")
```

#### Option 2: Pygame (Same as Windows)
Works on Linux with same API as Windows.

### macOS

#### Option 1: Pygame (Recommended)
Best option for macOS, same API as other platforms.

#### Option 2: hidapi
Low-level HID access for macOS.

**Installation:**
```bash
pip install hidapi
```

## DualSense Button/Axis Mapping

### Pygame Mapping

| Input | Pygame Index | Type | Range |
|-------|--------------|------|-------|
| Cross (✕) | Button 0 | Digital | 0/1 |
| Circle (○) | Button 1 | Digital | 0/1 |
| Square (□) | Button 2 | Digital | 0/1 |
| Triangle (△) | Button 3 | Digital | 0/1 |
| L1 | Button 4 | Digital | 0/1 |
| R1 | Button 5 | Digital | 0/1 |
| L2 (digital) | Button 6 | Digital | 0/1 |
| R2 (digital) | Button 7 | Digital | 0/1 |
| Create | Button 8 | Digital | 0/1 |
| Options | Button 9 | Digital | 0/1 |
| L3 | Button 10 | Digital | 0/1 |
| R3 | Button 11 | Digital | 0/1 |
| PS | Button 12 | Digital | 0/1 |
| Touchpad | Button 13 | Digital | 0/1 |
| Left Stick X | Axis 0 | Analog | -1.0 to 1.0 |
| Left Stick Y | Axis 1 | Analog | -1.0 to 1.0 |
| Right Stick X | Axis 2 | Analog | -1.0 to 1.0 |
| Right Stick Y | Axis 3 | Analog | -1.0 to 1.0 |
| L2 (analog) | Axis 4 | Analog | -1.0 to 1.0 |
| R2 (analog) | Axis 5 | Analog | -1.0 to 1.0 |

**Note:** Axis indices may vary by platform. Always test and verify.

### pydualsense Mapping

| Input | Property | Type | Range |
|-------|----------|------|-------|
| Cross (✕) | `state.cross` | Digital | True/False |
| Circle (○) | `state.circle` | Digital | True/False |
| Square (□) | `state.square` | Digital | True/False |
| Triangle (△) | `state.triangle` | Digital | True/False |
| L1 | `state.L1` | Digital | True/False |
| R1 | `state.R1` | Digital | True/False |
| L2 (digital) | `state.L2Btn` | Digital | True/False |
| R2 (digital) | `state.R2Btn` | Digital | True/False |
| Left Stick X | `state.LX` | Analog | 0-255 |
| Left Stick Y | `state.LY` | Analog | 0-255 |
| Right Stick X | `state.RX` | Analog | 0-255 |
| Right Stick Y | `state.RY` | Analog | 0-255 |
| L2 (analog) | `state.L2` | Analog | 0-255 |
| R2 (analog) | `state.R2` | Analog | 0-255 |

## Implementation Strategy

### Phase 1: Basic Input Capture (Pygame)

Create `src/dualsense_input.py`:

```python
import pygame
from typing import Optional
from controller_mapper import DualSenseState

class DualSenseInput:
    def __init__(self):
        pygame.init()
        pygame.joystick.init()
        self.joystick: Optional[pygame.joystick.Joystick] = None
        
    def connect(self) -> bool:
        """Connect to first available controller."""
        if pygame.joystick.get_count() == 0:
            return False
        
        self.joystick = pygame.joystick.Joystick(0)
        self.joystick.init()
        print(f"Connected: {self.joystick.get_name()}")
        return True
    
    def read_state(self) -> DualSenseState:
        """Read current controller state."""
        pygame.event.pump()
        
        if not self.joystick:
            return DualSenseState()
        
        return DualSenseState(
            # Face buttons
            button_cross=self.joystick.get_button(0),
            button_circle=self.joystick.get_button(1),
            button_square=self.joystick.get_button(2),
            button_triangle=self.joystick.get_button(3),
            
            # Shoulder buttons
            button_l1=self.joystick.get_button(4),
            button_r1=self.joystick.get_button(5),
            button_l2=self.joystick.get_button(6),
            button_r2=self.joystick.get_button(7),
            
            # Stick buttons
            button_l3=self.joystick.get_button(10),
            button_r3=self.joystick.get_button(11),
            
            # Menu buttons
            button_options=self.joystick.get_button(9),
            
            # D-pad (may be axes or buttons depending on mode)
            dpad_up=self.joystick.get_button(14) if self.joystick.get_numbuttons() > 14 else False,
            dpad_down=self.joystick.get_button(15) if self.joystick.get_numbuttons() > 15 else False,
            dpad_left=self.joystick.get_button(16) if self.joystick.get_numbuttons() > 16 else False,
            dpad_right=self.joystick.get_button(17) if self.joystick.get_numbuttons() > 17 else False,
            
            # Analog sticks
            left_stick_x=self.joystick.get_axis(0),
            left_stick_y=self.joystick.get_axis(1),
            right_stick_x=self.joystick.get_axis(2),
            right_stick_y=self.joystick.get_axis(3),
            
            # Analog triggers
            trigger_l2=(self.joystick.get_axis(4) + 1.0) / 2.0,  # Convert -1..1 to 0..1
            trigger_r2=(self.joystick.get_axis(5) + 1.0) / 2.0,
        )
```

### Phase 2: Integration with Emulator

Update `src/ngc_emulator.py` to accept live input:

```python
from dualsense_input import DualSenseInput
from controller_mapper import ControllerMapper

# In NGCEmulator.__init__:
self.dualsense = DualSenseInput()
self.mapper = ControllerMapper()

# In run loop:
if self.dualsense.connect():
    while self.running:
        # Read DualSense state
        ds_state = self.dualsense.read_state()
        
        # Map to NGC
        ngc_state = self.mapper.map(ds_state)
        
        # Update emulator
        self.update_controller_state(ngc_state)
        
        # Draw and poll
        self.draw()
        self.clock.tick(FPS)
```

### Phase 3: Latency Optimization

1. **Increase polling rate**: Poll controller at 1000Hz if possible
2. **Minimize processing**: Keep mapping logic fast
3. **Profile code**: Use `cProfile` to find bottlenecks
4. **Consider threading**: Separate input thread from main loop

## Testing DualSense Input

### Test Script

Create `tests/test_dualsense_input.py`:

```python
import pygame
import time

pygame.init()
pygame.joystick.init()

if pygame.joystick.get_count() == 0:
    print("No controller found!")
    exit(1)

joystick = pygame.joystick.Joystick(0)
joystick.init()

print(f"Controller: {joystick.get_name()}")
print(f"Axes: {joystick.get_numaxes()}")
print(f"Buttons: {joystick.get_numbuttons()}")
print(f"Hats: {joystick.get_numhats()}")
print("\nPress buttons and move sticks to test...")
print("Press Ctrl+C to exit\n")

try:
    while True:
        pygame.event.pump()
        
        # Print all button states
        buttons = [joystick.get_button(i) for i in range(joystick.get_numbuttons())]
        if any(buttons):
            print(f"Buttons: {buttons}")
        
        # Print all axis values
        axes = [f"{joystick.get_axis(i):.2f}" for i in range(joystick.get_numaxes())]
        print(f"Axes: {axes}", end='\r')
        
        time.sleep(0.016)  # ~60Hz
        
except KeyboardInterrupt:
    print("\nExiting...")
```

Run with:
```bash
python tests/test_dualsense_input.py
```

## Troubleshooting

### Controller Not Detected

**Windows:**
- Install DS4Windows or similar driver
- Try different USB ports
- Check Device Manager for "Wireless Controller"

**Linux:**
- Check `ls /dev/input/event*`
- Verify udev rules are set up
- Try `sudo chmod 666 /dev/input/event*` (temporary)

**macOS:**
- Ensure Bluetooth is enabled for wireless
- Try USB connection first
- Check System Preferences → Bluetooth

### Wrong Button Mappings

Button indices can vary by platform and driver. Always test with the test script above and adjust mappings accordingly.

### High Latency

- Use USB instead of Bluetooth
- Increase polling rate
- Minimize processing between input and output
- Profile code to find bottlenecks

### D-pad Not Working

Some drivers report D-pad as:
- Buttons (indices 14-17)
- Hat (axis with discrete values)
- Axes (separate X/Y axes)

Test to determine which method your system uses.

## Next Steps

1. **Implement `dualsense_input.py`** using pygame
2. **Test with test script** to verify button mappings
3. **Integrate with emulator** for live testing
4. **Measure latency** from button press to NGC signal
5. **Optimize** if latency exceeds target

## References

- [Pygame Joystick Documentation](https://www.pygame.org/docs/ref/joystick.html)
- [pydualsense GitHub](https://github.com/flok/pydualsense)
- [DualSense on PC Guide](https://www.pcgamingwiki.com/wiki/Controller:DualSense)
- [Linux evdev Documentation](https://python-evdev.readthedocs.io/)