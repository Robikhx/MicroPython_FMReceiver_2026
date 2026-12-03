"""
============================================================
Project: MicroPython FM Receiver 2026
File: test_tuner.py

Description:
Hardware test for the Si4703 FM tuner.
Verifies I2C communication, tuner initialization,
frequency tuning, volume control, mute control,
signal strength measurement and RDS reception.

Authors: Tarnita Robert, Marchis Daniel, Comsa Danut

Implementation:
Test script using the Si4703 driver implemented in
the src directory and the project's central configuration.

Technical References:
- Silicon Labs Si4703 Datasheet
- Silicon Labs AN230 Programming Guide
- Silicon Labs AN243: Using RDS/RBDS with the Si4703
- MicroPython I2C Documentation
============================================================
"""

import config
from si4703 import Si4703
import time

tuner = Si4703(
    config.I2C_SDA_PIN,
    config.I2C_SCL_PIN,
    config.TUNER_RESET_PIN,
    config.I2C_ID,
    config.I2C_FREQUENCY,
    config.TUNER_ADDRESS,
    config.TUNING_TIMEOUT_MS
)

print("Tuner test started")

# Set volume
tuner.set_volume(config.START_VOLUME)
print("Volume set to:", config.START_VOLUME)

# Tune using the non-blocking interface
print("Tuning to:", config.START_FREQUENCY / 10, "MHz")
tuner.start_tuning(config.START_FREQUENCY)

frequency = None

while frequency is None:
    frequency = tuner.poll_tuning()
    time.sleep_ms(config.TUNING_POLL_MS)

print("Tuned frequency:", frequency / 10, "MHz")

# Test mute
tuner.set_mute(True)
print("Muted")
time.sleep(1)

tuner.set_mute(False)
print("Unmuted")

# Read signal strength
for i in range(5):
    rssi = tuner.get_rssi()
    print("RSSI:", rssi)
    time.sleep_ms(config.RSSI_UPDATE_MS)

# Read RDS
print("Checking RDS...")
blocks = tuner.read_rds()

if blocks is not None:
    print("RDS blocks:", blocks)
else:
    print("No RDS data available")

print("Tuner test completed")