Here’s the GameCube (NGC) controller protocol as described in that mbed wiki page:

* #Electrical + line behavior

  * Logic is 3.3 V, bidirectional on a single DATA wire; the line is held high with a ~10 kΩ pull-up to 3.3 V. Controller power is 3.3 V; 5 V is used only for the rumble motor. The rumble’s 5 V is always present—rumble is enabled/disabled via a command bit. ([os.mbed.com][1])

* #Bit timing (critical)

  * Bit rate ≈ 4 µs/bit.
  * A “0” = 3 µs low then 1 µs high.
  * A “1” = 1 µs low then 3 µs high.
  * Transmissions end with a single high “stop bit.” ([os.mbed.com][1])

* #Polling cadence

  * Typical update interval is ~6 ms between polls (actual cadence depends on the game/video frame rate). ([os.mbed.com][1])

* #Console → Controller command (24 bits)

  * The standard poll command shown is: `0100 0000 0000 0011 0000 000(rumble)`; the last bit controls rumble (1 = on, 0 = off). After this 24-bit command (plus stop bit), the controller replies with its state. ([os.mbed.com][1])

* #Controller → Console response layout (64 bits / 8 bytes)

  * Byte 0: `0 0 0 0 Start Y X B A`
  * Byte 1: `1 L R Z D-Up D-Down D-Right D-Left`
  * Byte 2: Main stick X (0–255)
  * Byte 3: Main stick Y (0–255)
  * Byte 4: C-stick X (0–255)
  * Byte 5: C-stick Y (0–255)
  * Byte 6: Left analog trigger (0–255)
  * Byte 7: Right analog trigger (0–255) ([os.mbed.com][1])

* #Connector/pinout (from the same doc)

  * Yellow: +5 V (rumble)
  * Blue: +3.3 V (logic power)
  * Red: DATA (bidirectional, 3.3 V)
  * Green & White: GND ([os.mbed.com][1])

That’s what the document specifies: single-wire, 3.3 V active-high serial with tight microsecond-level timings, a 24-bit poll (rumble bit at the end), and a fixed 8-byte report containing buttons, both sticks, and both analog triggers. ([os.mbed.com][1])

[1]: https://os.mbed.com/users/christopherjwang/code/gamecube_controller/wiki/Homepage "
Homepage - 
 \| Mbed"
