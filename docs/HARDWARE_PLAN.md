# Hardware Implementation Plan

## Target Hardware: ESP32

### Why ESP32?
- **Sufficient processing power**: 240MHz dual-core
- **Built-in Bluetooth**: For wireless DualSense connection
- **USB Host capability**: Via USB OTG with external chip
- **GPIO with precise timing**: For NGC protocol bit-banging
- **Low cost**: ~$5-10 per unit
- **Active community**: Extensive libraries and examples

### ESP32 Specifications
- **CPU**: Xtensa dual-core 32-bit LX6, up to 240MHz
- **RAM**: 520KB SRAM
- **Flash**: 4MB+ (depending on module)
- **GPIO**: 34 pins (some input-only)
- **Bluetooth**: Classic + BLE 4.2
- **Operating voltage**: 3.3V (perfect for NGC protocol)
- **Development**: Arduino IDE, ESP-IDF, PlatformIO

## Hardware Components

### Required Components
1. **ESP32 Development Board**
   - Recommended: ESP32-DevKitC or ESP32-WROOM-32
   - Must have: USB port for programming, 3.3V output

2. **NGC Cable (Modified)**
   - Cut GameCube controller extension cable
   - Expose wires:
     - Yellow: +5V (rumble) - connect to external 5V if rumble needed
     - Blue: +3.3V (logic power) - connect to ESP32 3.3V out
     - Red: DATA - connect to ESP32 GPIO pin
     - Green/White: GND - connect to ESP32 GND

3. **Level Shifter (Optional)**
   - May not be needed since ESP32 is 3.3V native
   - Use if signal integrity issues arise

4. **Pull-up Resistor**
   - 10kΩ resistor from DATA line to 3.3V
   - May be built into ESP32 GPIO (configurable)

5. **USB Host Shield (for wired DualSense)**
   - MAX3421E-based USB host shield
   - Alternative: Use Bluetooth for wireless connection

6. **Power Supply**
   - 5V USB power for ESP32
   - Separate 5V for rumble motor (if implementing rumble)
   - Current requirements: ~500mA for ESP32 + controller

### Optional Components
- **Status LEDs**: Visual feedback for connection/activity
- **Configuration button**: Mode switching or pairing
- **Enclosure**: 3D printed case for finished product
- **Voltage regulator**: If using battery power

## Wiring Diagram

```
DualSense Controller
    |
    | (USB or Bluetooth)
    |
    v
ESP32 Development Board
    |
    | GPIO Pin (e.g., GPIO 16)
    | + 10kΩ pull-up to 3.3V
    |
    v
NGC DATA Line (Red wire)

ESP32 3.3V Out → NGC Blue wire (3.3V power)
ESP32 GND → NGC Green/White wires (GND)
External 5V → NGC Yellow wire (rumble, optional)
```

## GPIO Pin Selection

### Recommended Pins for NGC DATA
- **GPIO 16** or **GPIO 17**: Good for bit-banging, no special functions
- Avoid: GPIO 0, 2, 5, 12, 15 (boot mode pins)
- Avoid: GPIO 34-39 (input-only, no pull-up)

### Pin Configuration
```cpp
#define NGC_DATA_PIN 16
pinMode(NGC_DATA_PIN, OUTPUT);
// Enable internal pull-up if needed
pinMode(NGC_DATA_PIN, INPUT_PULLUP);
```

## Timing Considerations

### ESP32 Timing Capabilities
- **delayMicroseconds()**: Accurate to ~1µs
- **Direct register access**: For sub-microsecond precision
- **RMT peripheral**: Hardware-based timing (ideal for NGC protocol)
- **Interrupt latency**: ~2-3µs (acceptable for our use)

### Using RMT (Remote Control) Peripheral
The ESP32's RMT peripheral is perfect for NGC protocol:
- Hardware-based timing (no CPU jitter)
- Can generate precise pulse sequences
- 8 channels available
- Configurable clock divider for µs precision

Example RMT configuration for NGC:
```cpp
rmt_config_t config;
config.rmt_mode = RMT_MODE_TX;
config.channel = RMT_CHANNEL_0;
config.gpio_num = NGC_DATA_PIN;
config.clk_div = 80; // 1MHz clock (1µs resolution)
config.mem_block_num = 1;
```

## Development Workflow

### Phase 1: Breadboard Prototype
1. Connect ESP32 to breadboard
2. Wire NGC cable to breadboard
3. Add pull-up resistor
4. Test with emulator first
5. Verify signal timing with oscilloscope/logic analyzer

### Phase 2: Testing & Validation
1. Measure actual latency with logic analyzer
2. Test with real GameCube console
3. Verify all button combinations
4. Test analog stick precision
5. Stress test with rapid inputs

### Phase 3: PCB Design (Optional)
1. Design custom PCB with ESP32 module
2. Include proper power regulation
3. Add protection circuitry
4. Design enclosure mounting points
5. Order and assemble PCB

## Power Budget

| Component | Current Draw | Notes |
|-----------|--------------|-------|
| ESP32 (active) | 80-160mA | Depends on WiFi/BT usage |
| ESP32 (idle) | 20-40mA | With BT connected |
| DualSense (USB) | 500mA max | Provided by USB host |
| NGC rumble | 200-400mA | If implemented |
| **Total** | **~800mA** | Use 1A+ power supply |

## Bill of Materials (BOM)

| Item | Quantity | Est. Cost | Source |
|------|----------|-----------|--------|
| ESP32-DevKitC | 1 | $8-12 | Amazon, AliExpress |
| NGC extension cable | 1 | $5-10 | eBay, retro game stores |
| 10kΩ resistor | 1 | $0.10 | Electronics supplier |
| USB Host Shield | 1 | $5-15 | Amazon (if using USB) |
| Breadboard + wires | 1 set | $5-10 | Electronics supplier |
| USB cable (power) | 1 | $3-5 | Any electronics store |
| **Total (prototype)** | - | **$26-52** | - |

## Testing Equipment

### Essential
- **Multimeter**: Verify voltages and continuity
- **GameCube console**: Final testing target
- **USB cable**: For ESP32 programming

### Recommended
- **Logic analyzer**: Verify timing (Saleae, cheap clones)
- **Oscilloscope**: Signal quality analysis
- **Second NGC controller**: Reference comparison

### Nice to Have
- **3D printer**: Custom enclosure
- **Soldering station**: Clean connections
- **Heat shrink tubing**: Wire protection

## Safety Considerations

1. **Voltage levels**: ESP32 and NGC both use 3.3V logic (safe)
2. **Current limits**: Don't exceed GPIO current rating (12mA per pin)
3. **ESD protection**: Handle components on anti-static mat
4. **Polarity**: Double-check power connections before powering on
5. **Short circuits**: Verify wiring before connecting to GameCube

## Next Steps for Hardware

1. Order ESP32 development board
2. Acquire NGC extension cable
3. Set up development environment (Arduino IDE or PlatformIO)
4. Test basic GPIO timing with oscilloscope
5. Implement NGC protocol on ESP32
6. Test with emulator, then real hardware