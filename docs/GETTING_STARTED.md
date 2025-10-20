# Getting Started with DualSense to NGC Adapter

This guide will help you set up the development environment and start working with the adapter project.

## Prerequisites

### Software Requirements
- **Python 3.8 or higher**
- **pip** (Python package manager)
- **Git** (for version control)
- **Virtual environment** (recommended)

### Hardware Requirements (for testing)
- **DualSense Controller** (PS5 controller)
- **USB cable** or **Bluetooth** capability
- **Optional**: ESP32 development board for hardware testing
- **Optional**: GameCube console and NGC cable for final testing

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/DualSense_to_NGC.git
cd DualSense_to_NGC
```

### 2. Create Virtual Environment

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `pygame` - For emulator GUI and controller input
- `pydualsense` - DualSense-specific features
- `pytest` - Testing framework
- Other development tools

### 4. Verify Installation

Run the test suite to ensure everything is working:

```bash
pytest tests/ -v
```

You should see all tests passing.

## Running the Emulator

The NGC emulator allows you to test the protocol implementation without physical hardware.

### Basic Usage

```bash
python src/ngc_emulator.py
```

This will open a window showing:
- Button states (A, B, X, Y, L, R, Z, Start)
- D-pad states
- Analog stick positions (Main and C-stick)
- Trigger values (L and R)
- Timing statistics
- Event log

### Emulator Controls

- **ESC** - Quit the emulator
- **R** - Toggle rumble on/off

### Testing with Custom States

You can modify [`ngc_emulator.py`](../src/ngc_emulator.py) to test specific controller states:

```python
test_state = NGCControllerState(
    button_a=True,
    button_b=False,
    stick_x=200,  # 0-255, center=128
    stick_y=100,
    trigger_l=128
)
emulator.update_controller_state(test_state)
```

## Testing the Protocol

### Running Unit Tests

```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_ngc_protocol.py -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

### Manual Protocol Testing

Test the NGC protocol implementation directly:

```bash
python src/ngc_protocol.py
```

This will run example code showing:
- Controller state encoding/decoding
- Byte conversion
- Timing calculations
- Round-trip verification

### Testing the Mapper

Test the controller mapping system:

```bash
python src/controller_mapper.py
```

This demonstrates:
- DualSense to NGC mapping
- Analog value conversion
- Configuration save/load

## Project Structure

```
DualSense_to_NGC/
├── src/                    # Source code
│   ├── __init__.py
│   ├── ngc_protocol.py     # NGC protocol implementation
│   ├── controller_mapper.py # Input mapping
│   └── ngc_emulator.py     # Visual emulator
├── tests/                  # Unit tests
│   ├── __init__.py
│   └── test_ngc_protocol.py
├── docs/                   # Documentation
│   ├── ARCHITECTURE.md
│   ├── HARDWARE_PLAN.md
│   └── GETTING_STARTED.md
├── config/                 # Configuration files
│   └── default_mapping.json
├── requirements.txt        # Python dependencies
├── .gitignore
└── README.md
```

## Next Steps

### For Software Development

1. **Implement DualSense Input Capture**
   - Use `pygame` or `pydualsense` to read controller state
   - Create input handler module
   - Test with physical DualSense controller

2. **Integrate Components**
   - Connect input capture → mapper → emulator
   - Test end-to-end flow
   - Measure latency

3. **Add Features**
   - Multiple controller profiles
   - Configuration UI
   - Calibration tools

### For Hardware Development

1. **Set Up ESP32 Development**
   - Install Arduino IDE or PlatformIO
   - Install ESP32 board support
   - Test basic GPIO and timing

2. **Port Protocol to C++**
   - Convert Python protocol to C++
   - Use ESP32 RMT peripheral for timing
   - Test signal generation

3. **Physical Testing**
   - Wire ESP32 to NGC cable
   - Test with logic analyzer
   - Verify timing with oscilloscope
   - Test with real GameCube

## Troubleshooting

### Python Import Errors

If you get import errors, make sure you're in the project root directory and the virtual environment is activated:

```bash
# Check current directory
pwd  # Should show .../DualSense_to_NGC

# Activate virtual environment
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows
```

### Pygame Installation Issues

**On Linux**, you may need additional dependencies:
```bash
sudo apt-get install python3-dev python3-pygame
```

**On macOS**, use Homebrew:
```bash
brew install sdl2 sdl2_image sdl2_mixer sdl2_ttf
pip install pygame
```

### DualSense Not Detected

1. **USB Connection**: Try a different USB cable or port
2. **Bluetooth**: Ensure Bluetooth is enabled and controller is paired
3. **Permissions**: On Linux, you may need udev rules for controller access
4. **Drivers**: Windows may require DS4Windows or similar tools

### Test Failures

If tests fail:
1. Ensure all dependencies are installed: `pip install -r requirements.txt`
2. Check Python version: `python --version` (should be 3.8+)
3. Run tests with verbose output: `pytest tests/ -v -s`

## Development Workflow

### Making Changes

1. **Create a branch** for your feature
   ```bash
   git checkout -b feature/my-feature
   ```

2. **Make changes** to the code

3. **Run tests** to ensure nothing broke
   ```bash
   pytest tests/ -v
   ```

4. **Format code** (optional but recommended)
   ```bash
   black src/ tests/
   ```

5. **Commit changes**
   ```bash
   git add .
   git commit -m "Description of changes"
   ```

### Code Style

- Follow PEP 8 guidelines
- Use type hints where appropriate
- Add docstrings to functions and classes
- Keep functions focused and small
- Write tests for new features

## Resources

### Documentation
- [NGC Protocol Reference](../NGC_Controler_data.md)
- [Architecture Overview](ARCHITECTURE.md)
- [Hardware Plan](HARDWARE_PLAN.md)

### External Resources
- [NGC Protocol (mbed.org)](https://os.mbed.com/users/christopherjwang/code/gamecube_controller/wiki/Homepage)
- [ESP32 Documentation](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/)
- [Pygame Documentation](https://www.pygame.org/docs/)
- [DualSense on PC](https://www.pcgamingwiki.com/wiki/Controller:DualSense)

## Getting Help

- **Issues**: Open an issue on GitHub
- **Questions**: Check existing documentation first
- **Contributions**: See CONTRIBUTING.md (if available)

## What's Next?

Now that you have the development environment set up, you can:

1. **Explore the code** - Read through the source files to understand the implementation
2. **Run the emulator** - See the NGC protocol in action
3. **Write tests** - Add test cases for new features
4. **Implement DualSense input** - Connect a real controller
5. **Plan hardware** - Start thinking about ESP32 implementation

Happy coding! 🎮