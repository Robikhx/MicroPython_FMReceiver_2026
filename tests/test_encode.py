"""
============================================================
Project: MicroPython FM Receiver 2026
File: test_encode.py

Description:
Hardware test for the KY-040 rotary encoder.
Verifies rotary movement detection, direction tracking,
single clicks, double clicks and long button presses.

Authors: Tarnita Robert, Marchis Daniel, Comsa Danut

Implementation:
Test script using the RotaryEncoder driver implemented
in the src directory and the project's central configuration.

Technical References:
- Raspberry Pi Pico / RP2040 Documentation
- MicroPython GPIO Documentation
- MicroPython Interrupt Documentation
============================================================
"""

import config
from rotary_encoder import RotaryEncoder
import time

encoder = RotaryEncoder(
    config.ENCODER_CLK_PIN,
    config.ENCODER_DT_PIN,
    config.ENCODER_BUTTON_PIN,
    config.ENCODER_DIRECTION,
    config.ENCODER_STEPS_PER_CLICK,
    config.BUTTON_DEBOUNCE_MS,
    config.DOUBLE_CLICK_MS,
    config.LONG_PRESS_MS
)

print("Encoder test started")
print("Rotate the encoder or press its button. Press Ctrl+C to stop.")

counter = 0

try:
    while True:
        events = encoder.update()

        for event, value in events:

            if event == "ROTATE":
                counter += value
                print("Rotation:", value, "| Counter:", counter)

            elif event == "SINGLE":
                print("Single click")

            elif event == "DOUBLE":
                print("Double click")

            elif event == "LONG":
                print("Long press")

        time.sleep_ms(config.MAIN_LOOP_SLEEP_MS)

except KeyboardInterrupt:
    print("Encoder test stopped")
