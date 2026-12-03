# Micropico FM Receiver with Digital Tuning

**Digital Electronics 2 Final Project**
*Raspberry Pi Pico MicroPython Implementation*

<p align="center">
  <a href="https://robikhx.github.io/MicroPython_FMReceiver_2026/">
    <img src="https://img.shields.io/badge/docs-Sphinx%20Documentation-red" alt="Documentation">
  </a>
  <a href="https://github.com/Robikhx/MicroPython_FMReceiver_2026/blob/main/LICENSE">
    <img src="https://img.shields.io/github/license/Robikhx/MicroPython_FMReceiver_2026" alt="MIT License">
  </a>
</p>

## 1. Problem Statement & Solution Summary

### Problem Statement

Standard analog FM receivers lack precise digital frequency control, visual feedback, signal quality metrics, and preset station management. Furthermore, building compact embedded digital receivers requires tight timing coordination between real-time input devices (rotary encoders), I2C tuner ICs, and SPI visual displays without audio output degradation or UI lag.

### Solution

This project implements a fully digital FM radio receiver using the **Raspberry Pi Pico (RP2040)** running MicroPython. The system features:

- **Digital Tuning & RDS:** Real-time frequency control via an I2C-controlled **Si4703 FM tuner module**, capable of reading Signal Strength (RSSI) and RDS station text.
- **User Interface:** A low-power **Nokia 5110 LCD screen** (PCD8544 controller via SPI) displaying tuning frequency, RSSI bar
- **Input Control:** A **KY-040 Rotary Encoder** utilizing hardware interrupts for smooth frequency stepping and button-activated preset switching.
- **Isolated Audio:** Audio output is tapped directly from the Si4703 3.5mm jack into headphones or an external powered amplifier.

### Radio Data System (RDS)

The **Radio Data System (RDS)** is a standard that allows small amounts of digital information to be transmitted alongside the audio signal of an FM radio broadcast. It lets compatible receivers display information about the station or programme without interrupting the audio. Depending on the broadcaster, RDS can carry details such as the station name, programme information, radio text, and other service data.

<p align="center">
  <img src="images/block_diagram.png" width="650" alt="System Block Diagram"><br>
  <em>Figure 1: High-level hardware and communication bus block diagram of the Micropico FM Receiver.</em>
</p>

---

## 2. Team Members & Contributions

- **Robert Tarnita Gabriel**
  - **Role:** Lead Software Engineer & Source Control
  - **Responsibilities:** MicroPython driver integration (`Si4703`, `Nokia5110`, `RotaryEncoder`), interrupt-driven concurrency setup, software architecture, repository structure and management
- **Daniel Marchis Lucian**
  - **Role:** Hardware & Physical Assembly Engineer
  - **Responsibilities:** Component research, schematic design, wiring layout, power and physical breadboard assembly.
- **Danut Comsa Valentin**
  - **Role:** Test Engineer & Documentation Lead
  - **Responsibilities:** System parameter measurements (update rates, RSSI range, response latency), project poster design, verification testing, and video production.

---

## 3. Project Structure

Below is the repository directory layout for code execution, documentation generation, and submission assets:

```text
MicroPython_FMReceiver_2026/
├── docs/      # Sphinx documentation source files (.rst, conf.py) and build scripts
├── images/    # Hardware block diagrams, wiring schematics, prototype photos, and project poster
├── src/       # MicroPython hardware drivers, pin/system configuration, and main application loop
└── tests/     # Standalone hardware verification and unit test scripts for tuner, display, and encoder
```

---

## 4. Hardware Inventory & Assumptions

### Bill of Materials


| Quantity | Component Description                 | Interface / Specs               | Notes                                    |
| :------- | :------------------------------------ | :------------------------------ | :--------------------------------------- |
| 1x       | Raspberry Pi Pico                     | RP2040 Dual-Core ARM Cortex-M0+ | 3.3V Logic Level                         |
| 1x       | Si4703 FM Tuner Module                | I2C + 3.5mm Jack                | Includes headphone amp / antenna         |
| 1x       | Nokia 5110 Display (PCD8544)          | SPI (84x48 Graphic LCD)         | Backlit graphical LCD                    |
| 1x       | HW-322 / KY-040 Rotary Encoder Module | Quadrature + Push Button        | Includes pull-up resistors               |
| 1x       | 3.5mm Headphones                      | Analog Audio                    | **Audio source** (Cable acts as antenna) |
| 1x       | Breadboard & Jumper Wires             | N/A                             | Circuit interconnections                 |

### Key Assumptions & Limitations

1. **Audio Path:** The Pico **never** drives speaker loads directly via GPIO. Audio signals originate exclusively from the Si4703 3.5mm output jack.
2. **Antenna Requirement:** The Si4703 uses connected headphones or a 3.5mm auxiliary cable as speaker.
3. **Operating Voltage:** All modules run on the Pico’s 3.3V rail (`3V3_OUT`).

---

## 5. Wiring Diagram & Pinout Connection

<p align="center">
  <img src="images/wiring_schematic.png" width="650" alt="Hardware Wiring Schematic"><br>
  <em>Figure 2: Complete electrical wiring schematic connecting the Raspberry Pi Pico, Si4703 tuner, Nokia 5110 LCD, and KY-040 encoder.</em>
</p>

### Hardware Pin Mapping Table


| Component | Component Pin | Pico Pin Name | Pico Physical Pin | Function / Supply Details |
| :--- | :--- | :--- | :--- | :--- |
| **Si4703 Tuner** | VCC | 3V3_OUT | Pin 36 | Power (3.3V) |
| | GND | GND | Pin 38 | Common Ground |
| | SCLK (SCL) | GP5 | Pin 7 | I2C Clock |
| | SDIO (SDA) | GP4 | Pin 6 | I2C Data |
| | RST | GP6 | Pin 9 | Tuner Reset Pin |
| | SEN | 3V3_OUT | Pin 36 | I2C Interface Selection (HIGH) |
| **Nokia 5110 LCD** | VCC | 3V3_OUT | Pin 36 | Power (3.3V) |
| | GND | GND | Pin 38 | Common Ground |
| | CLK | GP18 (SPI0 SCK) | Pin 24 | SPI Serial Clock |
| | DIN (MOSI) | GP19 (SPI0 TX) | Pin 25 | SPI Data Input |
| | DC | GP20 | Pin 26 | Data / Command Control |
| | CE (CS) | GP17 | Pin 22 | Chip Enable |
| | RST | GP21 | Pin 27 | Display Reset |
| | LED | 3V3_OUT | Pin 36 | Backlight Supply |
| **KY-040 Encoder** | + | 3V3_OUT | Pin 36 | Power (3.3V) |
| | GND | GND | Pin 38 | Common Ground |
| | SW | GP12 | Pin 19 | Push Button |
| | DT | GP11 | Pin 20 | Rotary Channel B |
| | CLK | GP10 | Pin 21 | Rotary Channel A |


## 6. Software Architecture & Classes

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

### Component Class Justification

Each hardware driver encapsulates the state and communication details of its component (Si4703 registers, PCD8544 frame buffer, and encoder input state). The `FMRadio` class separates application logic from the hardware drivers, while `PresetManager` handles preset data and persistent storage independently. This modular structure makes the code easier to test, maintain, and extend.

---

## 7. Timing & Concurrency Plan

The firmware uses a short main loop together with GPIO interrupts for encoder input. It does not use a separate real-time task scheduler: interrupt callbacks capture input transitions, while the main loop processes events, advances tuner operations, and checks status at configured intervals.

| Activity | Execution Mechanism | Interval / Trigger | Behavior |
| :--- | :--- | :--- | :--- |
| **Encoder Decoding** | GPIO interrupts on CLK and DT | On each rising or falling edge | Captures quadrature transitions; accumulated rotation is read by the main loop. |
| **Button Handling** | GPIO edge interrupt + main-loop processing | 35 ms debounce; 350 ms double-click window; 800 ms long-press threshold | Classifies stable button input as `SINGLE`, `DOUBLE`, or `LONG` without waiting inside the interrupt callback. |
| **Main Application Loop** | Continuous loop with a short sleep | 1 ms sleep per iteration | Processes encoder events, advances tuning, updates status, and checks notification timeouts. |
| **Frequency Tuning** | Non-blocking Si4703 state machine | Tuning state checked every 10 ms; 1500 ms timeout | Starts tuning and polls the Si4703 status until the tuning operation completes or times out, without waiting in a blocking delay loop. |
| **RSSI Update** | Periodic I2C polling | Every 500 ms | Reads signal strength and redraws the interface only when the RSSI value changes. |
| **RDS Update** | Periodic I2C polling | Every 30 ms, when tuning is not in progress | Reads and decodes available RDS data, including Program Service and RadioText information. |
| **Display Update** | Event-driven rendering with differential SPI transfer | When displayed state changes | Redraws the relevant screen and transmits changed framebuffer data ranges. Identical frames do not generate display data transfers. |
| **Preset Storage** | File write through `PresetManager` | On a single click while in PRESET mode | Writes the selected frequency to `presets.json` on the Pico filesystem. This is a synchronous file operation, not an asynchronous background task. |

---

## 8. Setup & Operating Instructions

### Prerequisites & Dependencies

- **MicroPython Firmware:** v1.20 or later flashed to Raspberry Pi Pico.
- **Development Environment:** Thonny IDE, VS Code with MicroPico extension, or `rshell`.
- **USB Connection:** A suitable USB cable and the serial port assigned to the Raspberry Pi Pico.

### Installation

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

### Operating Instructions

1. **Power On:** Connect 3.5mm headphones or an aux cable connected to an amplifier to the Si4703 3.5mm jack, then power the Pico via USB.
2. **Frequency Tuning:** In RADIO mode, rotate the encoder clockwise to tune up (+0.1 MHz) or counter-clockwise to tune down (-0.1 MHz).
3. **Volume Control:** Single-click the encoder button to enter VOLUME mode. Rotate the encoder to increase or decrease the volume. Single-click again to return to RADIO mode.
4. **Preset Mode:** Double-click the encoder button to enter PRESET mode. Rotate the encoder to move through the preset slots. Selecting a populated slot tunes the receiver to its stored frequency; an empty slot can also be selected.
5. **Save a Preset:** While in PRESET mode, single-click the encoder button to save the current frequency to the selected slot. The value is written to `presets.json` and remains available after restarting the Pico. The receiver then returns to RADIO mode.
6. **Mute:** Press and hold the encoder button for at least 800 ms to toggle mute on or off. This action is available in any operating mode.
7. **Display Information:** The Nokia 5110 screen shows the current frequency, selected preset, RSSI signal level, RDS station name/RadioText when available, and the current interface or notification state.

---

## 9. Evidence of Testing

### Prototype Screenshots

<p align="center">
   <img src="images/prototype_photo.jpeg" width="250" alt="Breadboard Prototype"><br>
   <em>Figure 3: Fully assembled breadboard prototype with active Nokia 5110 UI display, Si4703 audio output and KY-040 Encoder.</em>
</p>

### Individual Components Testing

| **Si4703 Tuner** | **Nokia 5110 LCD** | **KY-040 Encoder** |
| :---: | :---: | :---: |
| <video src="https://github.com/user-attachments/assets/2e4a67d3-b4df-41c0-bd82-a52d9042524d" width="280"></video> | <video src="https://github.com/user-attachments/assets/4269456c-361e-4bf9-9ce0-d12fa060c203" width="280"></video> | <video src="https://github.com/user-attachments/assets/a85f7772-ae6c-4a36-b411-d72eab1706bd" width="280"></video> |

## 10. Deliverables & Presentation Links

The following video demonstrates the complete FM receiver in operation, showcasing digital frequency tuning, volume control, preset management, mute functionality, and the Nokia 5110 display interface.

### Project Demonstration

https://github.com/user-attachments/assets/076a71ef-7b75-4310-9f53-b573b2ac2003

<p align="center">
  <img src="images/poster.png" width="400" alt="Project Poster"><br>
  <em>Figure 4: Final project presentation poster summarizing architecture, hardware design, and verification metrics.</em>
</p>

---

## 11. License

- **License:** Open-source under the [MIT License](LICENSE).
