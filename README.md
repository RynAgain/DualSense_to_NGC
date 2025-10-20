# DualSense to NGC Adapter

A hardware/software project to use PlayStation 5 DualSense controllers with Nintendo GameCube consoles via a custom adapter with sub-frame latency.

## Project Overview

This adapter converts DualSense controller inputs to GameCube (NGC) controller protocol signals in real-time, enabling modern controllers to work with classic GameCube hardware.

### Key Features

- **Low Latency**: Target <6ms total latency (well under 1 frame @ 60fps)
- **Full Button Mapping**: Configurable button layouts for different games
- **Analog Precision**: Accurate stick and trigger conversion
- **Visual Testing**: Built-in emulator for development without hardware
- **Extensible**: Support for multiple controller profiles

### Project Status

🚧 **In Development** - Currently in prototype phase

- ✅ NGC protocol implementation
- ✅ Controller mapping system
- ✅ Visual emulator for testing
- ✅ Hardware planning (ESP32)
- ✅ Comprehensive documentation
- **➡️ NEXT: DualSense input capture** - [See implementation guide](docs/DUALSENSE_INPUT.md)
- ⏳ Integration testing (planned)
- ⏳ ESP32 firmware (planned)

## Architecture

```
DualSense Controller → Input Capture → Mapper → NGC Protocol → GameCube
                                                      ↓
                                              Emulator (Testing)
```

### Components

1. **NGC Protocol** ([`src/ngc_protocol.py`](src/ngc_protocol.py))
   - Implements GameCube controller protocol
   - Handles precise timing requirements (4µs per bit)
   - Encodes/decodes 64-bit controller state

2. **Controller Mapper** ([`src/controller_mapper.py`](src/controller_mapper.py))
   - Maps DualSense inputs to NGC format
   - Configurable button layouts
   - Deadzone and sensitivity controls
   - Analog value conversion

3. **NGC Emulator** ([`src/ngc_emulator.py`](src/ngc_emulator.py))
   - Visual representation of controller state
   - Timing verification and statistics
   - Testing without physical hardware

## Quick Start

### Prerequisites

- Python 3.8+
- DualSense controller (USB or Bluetooth)
- For hardware: ESP32 development board, NGC cable

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/DualSense_to_NGC.git
cd DualSense_to_NGC

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Emulator

Test the NGC protocol implementation without hardware:

```bash
python src/ngc_emulator.py
```

**Controls:**
- `ESC` - Quit
- `R` - Toggle rumble

### Running Tests

```bash
pytest tests/ -v
```

## NGC Protocol Specifications

### Electrical
- **Logic Level**: 3.3V
- **Interface**: Single bidirectional DATA wire
- **Pull-up**: ~10kΩ to 3.3V
- **Power**: 3.3V (logic), 5V (rumble motor)

### Timing
- **Bit Rate**: ~4µs per bit
- **Logic 0**: 3µs LOW, 1µs HIGH
- **Logic 1**: 1µs LOW, 3µs HIGH
- **Poll Interval**: ~6ms (game-dependent)

### Data Format

**Poll Command** (Console → Controller): 24 bits
```
0100 0000 0000 0011 0000 000R
                            └─ Rumble bit
```

**Response** (Controller → Console): 64 bits (8 bytes)
```
Byte 0: 0 0 0 0 Start Y X B A
Byte 1: 1 L R Z D-Up D-Down D-Right D-Left
Byte 2: Main stick X (0-255)
Byte 3: Main stick Y (0-255)
Byte 4: C-stick X (0-255)
Byte 5: C-stick Y (0-255)
Byte 6: Left trigger (0-255)
Byte 7: Right trigger (0-255)
```

## Button Mapping

Default DualSense → NGC mapping:

| DualSense | NGC | Notes |
|-----------|-----|-------|
| Cross (✕) | A | Primary action |
| Circle (○) | B | Secondary action |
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

Mappings are fully configurable via [`config/default_mapping.json`](config/default_mapping.json).

## Hardware Implementation

### Target Platform: ESP32

**Why ESP32?**
- 240MHz dual-core processor
- Built-in Bluetooth for wireless DualSense
- 3.3V native (matches NGC logic level)
- Hardware RMT peripheral for precise timing
- Low cost (~$5-10)

### Bill of Materials

| Component | Quantity | Est. Cost |
|-----------|----------|-----------|
| ESP32-DevKitC | 1 | $8-12 |
| NGC extension cable | 1 | $5-10 |
| 10kΩ resistor | 1 | $0.10 |
| USB Host Shield (optional) | 1 | $5-15 |
| Breadboard + wires | 1 set | $5-10 |
| **Total** | - | **$26-52** |

### Wiring

```
DualSense (USB/BT) → ESP32 GPIO 16 → NGC DATA (Red)
ESP32 3.3V → NGC 3.3V (Blue)
ESP32 GND → NGC GND (Green/White)
External 5V → NGC 5V (Yellow, rumble)
```

See [`docs/HARDWARE_PLAN.md`](docs/HARDWARE_PLAN.md) for detailed hardware documentation.

## Development Roadmap

### Phase 1: Software Prototype (In Progress)
- [x] NGC protocol implementation
- [x] Controller mapping system
- [x] Visual emulator
- [x] Unit tests
- [x] Documentation and guides
- [ ] **DualSense input capture** ← Current focus
- [ ] Integration testing

### Phase 2: Hardware Prototype
- [ ] ESP32 firmware (C++)
- [ ] RMT peripheral for timing
- [ ] Bluetooth DualSense pairing
- [ ] Physical wiring and testing
- [ ] Latency measurement

### Phase 3: Optimization
- [ ] Sub-1ms latency target
- [ ] Multiple controller profiles
- [ ] Configuration interface
- [ ] PCB design (optional)

### Phase 4: Polish
- [ ] Enclosure design
- [ ] LED status indicators
- [ ] Firmware updates
- [ ] Documentation

## Documentation

### Getting Started
- [`docs/GETTING_STARTED.md`](docs/GETTING_STARTED.md) - **Start here!** Setup and installation guide

### Implementation Guides
- [`docs/DUALSENSE_INPUT.md`](docs/DUALSENSE_INPUT.md) - **Next step:** DualSense controller input capture
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) - System architecture and design
- [`docs/HARDWARE_PLAN.md`](docs/HARDWARE_PLAN.md) - Hardware implementation details

### Reference
- [`NGC_Controler_data.md`](NGC_Controler_data.md) - NGC protocol reference
- [`project_start.md`](project_start.md) - Initial project notes

## Testing

### Unit Tests
```bash
pytest tests/test_ngc_protocol.py -v
```

### Emulator Testing
```bash
python src/ngc_emulator.py
```

### Hardware Testing (Future)
- Logic analyzer verification
- Oscilloscope timing analysis
- Real GameCube testing

## Contributing

This is a personal learning project, but suggestions and feedback are welcome!

### Development Setup

```bash
# Install development dependencies
pip install -r requirements.txt

# Run tests
pytest tests/ -v

# Format code
black src/ tests/

# Lint code
pylint src/ tests/
```

## Latency Analysis

### Target Budget (60fps = 16.67ms per frame)

| Component | Latency | Notes |
|-----------|---------|-------|
| DualSense USB polling | 1-4ms | USB HID standard |
| Input processing | <1ms | Mapping logic |
| NGC signal generation | 0.256ms | 64 bits @ 4µs/bit |
| **Total** | **<6ms** | ~36% of frame budget |

This leaves plenty of headroom for the GameCube's own processing.

## License

This project is for educational purposes. GameCube and DualSense are trademarks of their respective owners.

## Acknowledgments

- NGC protocol documentation from [mbed.org](https://os.mbed.com/users/christopherjwang/code/gamecube_controller/wiki/Homepage)
- Inspiration from various controller adapter projects
- GameCube and retro gaming communities

## Contact

For questions or suggestions, please open an issue on GitHub.

---

**Note**: This project is in active development. Hardware implementation is planned but not yet complete. The software prototype is functional for testing and development purposes.
