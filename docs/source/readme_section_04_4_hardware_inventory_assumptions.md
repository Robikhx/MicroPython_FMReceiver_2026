# 4. Hardware Inventory & Assumptions

## Bill of Materials


| Quantity | Component Description                 | Interface / Specs               | Notes                                    |
| :------- | :------------------------------------ | :------------------------------ | :--------------------------------------- |
| 1x       | Raspberry Pi Pico                     | RP2040 Dual-Core ARM Cortex-M0+ | 3.3V Logic Level                         |
| 1x       | Si4703 FM Tuner Module                | I2C + 3.5mm Jack                | Includes headphone amp / antenna         |
| 1x       | Nokia 5110 Display (PCD8544)          | SPI (84x48 Graphic LCD)         | Backlit graphical LCD                    |
| 1x       | HW-322 / KY-040 Rotary Encoder Module | Quadrature + Push Button        | Includes pull-up resistors               |
| 1x       | 3.5mm Headphones                      | Analog Audio                    | **Audio source** (Cable acts as antenna) |
| 1x       | Breadboard & Jumper Wires             | N/A                             | Circuit interconnections                 |

## Key Assumptions & Limitations

1. **Audio Path:** The Pico **never** drives speaker loads directly via GPIO. Audio signals originate exclusively from the Si4703 3.5mm output jack.
2. **Antenna Requirement:** The Si4703 uses connected headphones or a 3.5mm auxiliary cable as speaker.
3. **Operating Voltage:** All modules run on the Pico’s 3.3V rail (`3V3_OUT`).

---

