"""
============================================================
Project: MicroPython FM Receiver 2026
File: main.py

Description:
Main FM radio application. Coordinates the Si4703 tuner,
Nokia 5110 display, interrupt-driven encoder, RDS and presets.
Runtime tuning is asynchronous; display updates are event-based.

Authors: Tarnita Robert, Marchis Daniel, Comsa Danut

Implementation:
Original application logic and system integration.

Technical References:
- MicroPython Documentation
- Silicon Labs Si4703 Datasheet
- Silicon Labs AN230 Programming Guide
- Silicon Labs AN243 RDS/RBDS Application Note
============================================================
"""

import time
import config

from si4703 import Si4703
from nokia5110 import Nokia5110
from rotary_encoder import RotaryEncoder
from presets import PresetManager
from FMRadio import FMRadio

if __name__ == "__main__":
    try:
        radio = FMRadio()
        radio.run()
    except Exception as error:
        print("FM Receiver error:", repr(error))
