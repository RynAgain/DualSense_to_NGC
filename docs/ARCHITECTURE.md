# DualSense to NGC Adapter - Architecture

## Project Overview
An adapter that converts DualSense (PS5) controller inputs to GameCube (NGC) controller protocol signals with sub-frame latency (<16.67ms @ 60fps).

## System Components

### 1. Input Layer (DualSense Controller)
- **Connection**: USB or Bluetooth
- **Protocol**: DirectInput/XInput on Windows, native HID on Linux
- **Inputs to capture**:
  - Buttons: 14+ digital buttons
  - Analog sticks: 2x (L/R stick with X/Y axes)
  - Triggers: 2x analog (L2/R2)
  - Gyroscope/Accelerometer (optional for future features)

### 2. Processing Layer (Adapter Logic)
- **Prototype**: Python (pygame for testing)
- **Production**: C/C++ on ESP32
- **Functions**:
  - Read DualSense input state
  - Map DualSense inputs to NGC button layout
  - Convert analog values (0-255 range for NGC)
  - Generate NGC protocol bit stream
  - Handle timing-critical signal generation

### 3. Output Layer (NGC Protocol)
- **Physical**: Single bidirectional data wire (3.3V logic)
- **Timing**: 4µs per bit, ~6ms polling interval
- **Format**: 64-bit response to 24-bit poll command

## Latency Budget

| Component | Target Latency | Notes |
|-----------|---------------|-------|
| DualSense USB polling | 1-4ms | USB HID standard |
| Input processing | <1ms | Mapping logic |
| NGC signal generation | 0.256ms | 64 bits @ 4µs/bit |
| **Total** | **<6ms** | Well under 1 frame @ 60fps |

## Development Phases

### Phase 1: Emulator & Testing (Current)
- Build NGC protocol simulator
- Create visual feedback system
- Implement timing verification
- Test signal generation accuracy

### Phase 2: Python Prototype
- DualSense input capture
- Button mapping configuration
- NGC protocol implementation
- End-to-end testing with emulator

### Phase 3: Hardware Implementation
- Port to C/C++ for ESP32
- Optimize for real-time performance
- Physical wiring and testing
- Latency measurement and optimization

## NGC Protocol Reference

### Electrical Specs
- Logic level: 3.3V
- Pull-up: ~10kΩ to 3.3V
- Single bidirectional DATA wire
- Power: 3.3V (logic), 5V (rumble motor)

### Bit Timing
- Bit rate: ~4µs per bit
- Logic 0: 3µs LOW, 1µs HIGH
- Logic 1: 1µs LOW, 3µs HIGH
- Stop bit: Single HIGH pulse

### Poll Command (Console → Controller)
24 bits: `0100 0000 0000 0011 0000 000R`
- R = Rumble bit (1=on, 0=off)

### Response Format (Controller → Console)
64 bits (8 bytes):
- Byte 0: `0 0 0 0 Start Y X B A`
- Byte 1: `1 L R Z D-Up D-Down D-Right D-Left`
- Byte 2: Main stick X (0-255)
- Byte 3: Main stick Y (0-255)
- Byte 4: C-stick X (0-255)
- Byte 5: C-stick Y (0-255)
- Byte 6: Left trigger (0-255)
- Byte 7: Right trigger (0-255)

## Button Mapping Strategy

### DualSense → NGC Mapping (Proposed)
| DualSense | NGC | Notes |
|-----------|-----|-------|
| Cross (X) | A | Primary action |
| Circle (O) | B | Secondary action |
| Square (□) | X | Special action |
| Triangle (△) | Y | Special action |
| L1 | L | Digital shoulder |
| R1 | R | Digital shoulder |
| L2 (analog) | L-trigger | Analog trigger |
| R2 (analog) | R-trigger | Analog trigger |
| L3 (stick click) | Z | Alternative mapping |
| Options | Start | Menu |
| D-Pad | D-Pad | Direct mapping |
| Left Stick | Main Stick | Direct mapping |
| Right Stick | C-Stick | Direct mapping |

### Alternative Mappings
- Can be configured via config file
- Support for multiple profiles
- Consider game-specific optimizations

## Testing Strategy

### Emulator Requirements
1. Simulate NGC console polling behavior
2. Visual representation of controller state
3. Timing analysis and verification
4. Logged output for debugging
5. Latency measurement tools

### Test Cases
1. Button press/release timing
2. Analog stick precision and range
3. Trigger analog values
4. Simultaneous input handling
5. Rapid input sequences
6. Edge cases (max values, transitions)

## Future Enhancements
- Wireless operation (Bluetooth DualSense → ESP32)
- Multiple controller profiles
- Gyro-based features (motion controls)
- Adaptive triggers feedback
- LED status indicators
- Configuration via web interface