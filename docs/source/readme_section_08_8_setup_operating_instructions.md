# 8. Setup & Operating Instructions

## Prerequisites & Dependencies

- **MicroPython Firmware:** v1.20 or later flashed to Raspberry Pi Pico.
- **Development Environment:** Thonny IDE, VS Code with MicroPico extension, or `rshell`.
- **USB Connection:** A suitable USB cable and the serial port assigned to the Raspberry Pi Pico.

## Installation

1. Flash the latest MicroPython `.uf2` image onto the Raspberry Pi Pico.
2. Clone this repository and enter the project directory:
   ```bash
   git clone https://github.com/Robikhx/MicroPython_FMReceiver_2026
   cd MicroPython_FMReceiver_2026
   ```
3. Upload all required source files from `src/` to the root of the Pico filesystem. Replace `COM3` with the serial port assigned to your board:
   ```bash
   ampy --port COM3 put src/config.py
   ampy --port COM3 put src/si4703.py
   ampy --port COM3 put src/nokia5110.py
   ampy --port COM3 put src/rotary_encoder.py
   ampy --port COM3 put src/presets.py
   ampy --port COM3 put src/FMRadio.py
   ampy --port COM3 put src/main.py
   ```
4. Run `main.py` from the Pico filesystem. On first startup, `PresetManager` creates `presets.json` using the default preset values if the file is not already present.

## Operating Instructions

1. **Power On:** Connect 3.5mm headphones or an aux cable connected to an amplifier to the Si4703 3.5mm jack, then power the Pico via USB.
2. **Frequency Tuning:** In RADIO mode, rotate the encoder clockwise to tune up (+0.1 MHz) or counter-clockwise to tune down (-0.1 MHz).
3. **Volume Control:** Single-click the encoder button to enter VOLUME mode. Rotate the encoder to increase or decrease the volume. Single-click again to return to RADIO mode.
4. **Preset Mode:** Double-click the encoder button to enter PRESET mode. Rotate the encoder to move through the preset slots. Selecting a populated slot tunes the receiver to its stored frequency; an empty slot can also be selected.
5. **Save a Preset:** While in PRESET mode, single-click the encoder button to save the current frequency to the selected slot. The value is written to `presets.json` and remains available after restarting the Pico. The receiver then returns to RADIO mode.
6. **Mute:** Press and hold the encoder button for at least 800 ms to toggle mute on or off. This action is available in any operating mode.
7. **Display Information:** The Nokia 5110 screen shows the current frequency, selected preset, RSSI signal level, RDS station name/RadioText when available, and the current interface or notification state.

---

