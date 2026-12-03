# 6. Software Architecture & Classes

The codebase is organized into modular classes and configuration modules to enforce encapsulation and code reusability:

1. **`Si4703` ([`src/si4703.py`](https://github.com/Robikhx/MicroPython_FMReceiver_2026/blob/main/src/si4703.py)):**
   - Encapsulates I2C communications with the Silicon Labs Si4703 chip.
   - Handles initialization sequence, hardware reset, channel frequency calculation ($MHz \leftrightarrow \text{Channel ID}$), volume adjustment, RSSI register polling, and RDS block access.
2. **`Nokia5110` ([`src/nokia5110.py`](https://github.com/Robikhx/MicroPython_FMReceiver_2026/blob/main/src/nokia5110.py)):**
   - Encapsulates SPI communication with the PCD8544 display controller.
   - Manages an 84x48 frame buffer, custom typography rendering, RSSI signal bar drawing routines, and differential screen updates that transmit only changed data ranges.
3. **`RotaryEncoder` ([`src/rotary_encoder.py`](https://github.com/Robikhx/MicroPython_FMReceiver_2026/blob/main/src/rotary_encoder.py)):**
   - Provides quadrature decoding using GPIO interrupts on both encoder channels (`Pin.IRQ_RISING` / `Pin.IRQ_FALLING`).
   - Handles button-edge detection in the interrupt callback, while debouncing and single-click, double-click, and long-press classification are processed by the application loop.
4. **`config.py` ([`src/config.py`](https://github.com/Robikhx/MicroPython_FMReceiver_2026/blob/main/src/config.py)):**
   - Centralizes GPIO pin mappings, I2C/SPI bus parameters, tuning limits, default station presets, and timing values for encoder handling and tuner polling.
5. **`main.py` ([`src/main.py`](https://github.com/Robikhx/MicroPython_FMReceiver_2026/blob/main/src/main.py)):**
   - Acts as the program entry point. It creates the `FMRadio` application object and starts its main execution loop.
6. **`FMRadio` ([`src/FMRadio.py`](https://github.com/Robikhx/MicroPython_FMReceiver_2026/blob/main/src/FMRadio.py)):**
   - Implements the main application controller and coordinates the tuner, display, rotary encoder, and preset manager.
   - Maintains the radio state (frequency, volume, operating mode, mute status, and selected preset), processes encoder events, manages non-blocking frequency tuning, updates RSSI/RDS information, and refreshes the display when the interface state changes.
7. **`PresetManager` ([`src/presets.py`](https://github.com/Robikhx/MicroPython_FMReceiver_2026/blob/main/src/presets.py)):**
   - Manages the station preset list and loads saved values from `presets.json` on startup.
   - Saves preset changes to the Pico filesystem so selected station frequencies are retained after a restart. If the file does not yet exist, the default presets from `config.py` are written during initialization.

## Component Class Justification

Each hardware driver encapsulates the state and communication details of its component (Si4703 registers, PCD8544 frame buffer, and encoder input state). The `FMRadio` class separates application logic from the hardware drivers, while `PresetManager` handles preset data and persistent storage independently. This modular structure makes the code easier to test, maintain, and extend.

---

