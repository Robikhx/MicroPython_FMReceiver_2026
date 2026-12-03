# 5. Wiring Diagram & Pinout Connection

<p align="center">
  <img src="images/wiring_schematic.png" width="650" alt="Hardware Wiring Schematic"><br>
  <em>Figure 2: Complete electrical wiring schematic connecting the Raspberry Pi Pico, Si4703 tuner, Nokia 5110 LCD, and KY-040 encoder.</em>
</p>

## Hardware Pin Mapping Table


| Component | Component Pin | Pico Pin Name | Pico Physical Pin | Function / Supply Details |
| :--- | :--- | :--- | :--- | :--- |
| **Si4703 Tuner** | VCC | 3V3_OUT | Pin 36 | Power (3.3V) |
| | GND | GND | Pin 38 | Common Ground |
| | SCLK (SCL) | GP5 | Pin 6 | I2C Clock |
| | SDIO (SDA) | GP4 | Pin 7 | I2C Data |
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


