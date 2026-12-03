"""
============================================================
Project: MicroPython FM Receiver 2026
File: config.py

Description:
Central configuration for GPIO assignments, bus settings,
radio frequencies, volume, encoder timing and polling.

Authors: Tarnita Robert, Marchis Daniel, Comsa Danut

Implementation:
Original project configuration.

Technical References:
- Raspberry Pi Pico / RP2040 Documentation
- MicroPython machine module documentation
============================================================
"""

# Si4703 FM tuner - I2C0
I2C_ID = 0
I2C_SDA_PIN = 4
I2C_SCL_PIN = 5
TUNER_RESET_PIN = 6
TUNER_ADDRESS = 0x10
I2C_FREQUENCY = 100000

# Nokia 5110 display - SPI0
SPI_ID = 0
SPI_SCK_PIN = 18
SPI_MOSI_PIN = 19
DISPLAY_DC_PIN = 20
DISPLAY_CS_PIN = 17
DISPLAY_RESET_PIN = 21
DISPLAY_BAUDRATE = 1000000
DISPLAY_CONTRAST = 0xB8
DISPLAY_ROTATE_180 = True

# KY-040 rotary encoder - matching README and tests/test_encode.py
ENCODER_CLK_PIN = 10
ENCODER_DT_PIN = 11
ENCODER_BUTTON_PIN = 12
ENCODER_DIRECTION = 1
ENCODER_STEPS_PER_CLICK = 4
BUTTON_DEBOUNCE_MS = 35
DOUBLE_CLICK_MS = 350
LONG_PRESS_MS = 800

# FM radio settings. Frequencies use 0.1 MHz units.
START_FREQUENCY = 990       # 99.0 MHz
MIN_FREQUENCY = 875         # 87.5 MHz
MAX_FREQUENCY = 1080        # 108.0 MHz
FREQUENCY_STEP = 1          # 0.1 MHz
START_VOLUME = 4
MIN_VOLUME = 0
MAX_VOLUME = 15

# Presets. None represents an empty slot.
PRESETS = [990, 1030, 1034, None, None, None, None]
PRESET_FILE = "presets.json"

# Tuner polling. RDSR is held for at least 40 ms by the Si4703,
# therefore poll faster than that to avoid missing available groups.
RSSI_UPDATE_MS = 500
RDS_UPDATE_MS = 30
TUNING_POLL_MS = 10
TUNING_TIMEOUT_MS = 1500
NOTIFICATION_DURATION_MS = 2000

# Main loop remains short; encoder rotation is captured by GPIO IRQs.
MAIN_LOOP_SLEEP_MS = 1
