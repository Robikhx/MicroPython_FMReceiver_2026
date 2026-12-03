"""
============================================================
Project: MicroPython FM Receiver 2026
File: test_display.py

Description:
Hardware test for the Nokia 5110 / PCD8544 display.
Verifies display initialization, framebuffer rendering,
radio interface, volume display and preset visualization.

Authors: Tarnita Robert, Marchis Daniel, Comsa Danut

Implementation:
Test script using the Nokia5110 driver implemented in
the src directory and the project's central configuration.

Technical References:
- Philips PCD8544 LCD Controller Datasheet
- MicroPython FrameBuffer Documentation
- Raspberry Pi Pico / RP2040 Documentation
============================================================
"""

import config
from nokia5110 import Nokia5110
import time

display = Nokia5110(
    config.SPI_ID,
    config.DISPLAY_SCK_PIN if hasattr(config, "DISPLAY_SCK_PIN") else config.SPI_SCK_PIN,
    config.SPI_MOSI_PIN,
    config.DISPLAY_DC_PIN,
    config.DISPLAY_CS_PIN,
    config.DISPLAY_RESET_PIN,
    config.DISPLAY_BAUDRATE,
    config.DISPLAY_CONTRAST,
    config.DISPLAY_ROTATE_180
)

print("Display test started")

display.show_message("DISPLAY OK")
time.sleep(2)

display.show_radio(
    config.START_FREQUENCY,
    0,
    35,
    station="TEST FM",
    radiotext="DISPLAY TEST",
    muted=False
)
time.sleep(3)

display.show_volume(config.START_VOLUME)
time.sleep(2)

display.show_presets(0, config.PRESETS[0])
time.sleep(2)

display.clear()
display.show_message("TEST DONE")

print("Display test completed")