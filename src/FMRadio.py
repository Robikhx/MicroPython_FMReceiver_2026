"""
============================================================
Project: MicroPython FM Receiver 2026
File: FMRadio.py

Description:
Main FM radio controller class. Coordinates the Si4703
tuner, Nokia 5110 display, KY-040 rotary encoder and
preset manager. Handles radio state, non-blocking frequency
tuning, volume, mute, presets, RSSI, RDS decoding and
display updates.

Authors: Tarnita Robert, Marchis Daniel, Comsa Danut

Implementation:
Original application logic and hardware integration
developed for this project.

Technical References:
- MicroPython Documentation
- Raspberry Pi Pico / RP2040 Documentation
- Silicon Labs Si4703 Datasheet
- Silicon Labs AN230 Programming Guide
- Philips PCD8544 LCD Controller Datasheet
============================================================
"""

import time
import config

from si4703 import Si4703
from nokia5110 import Nokia5110
from rotary_encoder import RotaryEncoder
from presets import PresetManager

class FMRadio:
    def __init__(self):
        # Initialize the FM tuner.
        self.tuner = Si4703(
            config.I2C_SDA_PIN,
            config.I2C_SCL_PIN,
            config.TUNER_RESET_PIN,
            config.I2C_ID,
            config.I2C_FREQUENCY,
            config.TUNER_ADDRESS,
            config.TUNING_TIMEOUT_MS
        )

        # Initialize the Nokia 5110 display (SPI, not I2C).
        self.display = Nokia5110(
            config.SPI_ID,
            config.SPI_SCK_PIN,
            config.SPI_MOSI_PIN,
            config.DISPLAY_DC_PIN,
            config.DISPLAY_CS_PIN,
            config.DISPLAY_RESET_PIN,
            config.DISPLAY_BAUDRATE,
            config.DISPLAY_CONTRAST,
            config.DISPLAY_ROTATE_180
        )

        # Initialize the KY-040 encoder using the README pinout.
        self.encoder = RotaryEncoder(
            config.ENCODER_CLK_PIN,
            config.ENCODER_DT_PIN,
            config.ENCODER_BUTTON_PIN,
            config.ENCODER_DIRECTION,
            config.ENCODER_STEPS_PER_CLICK,
            config.BUTTON_DEBOUNCE_MS,
            config.DOUBLE_CLICK_MS,
            config.LONG_PRESS_MS
        )

        self.presets = PresetManager(config.PRESET_FILE, config.PRESETS)

        # Radio state. frequency is the requested/displayed frequency;
        # tuned_frequency is the last confirmed tuner frequency.
        self.frequency = config.START_FREQUENCY
        self.tuned_frequency = config.START_FREQUENCY
        self.pending_frequency = None
        self.last_tuning_poll = time.ticks_ms()

        self.volume = config.START_VOLUME
        self.mode = "RADIO"       # RADIO, VOLUME or PRESET
        self.muted = False
        self.preset_index = 0

        # RSSI / RDS polling timestamps.
        now = time.ticks_ms()
        self.rssi = 0
        self.last_rssi_update = now
        self.last_rds_update = now

        # RDS station name and RadioText state.
        self.program_id = None
        self.station = ""
        self.radiotext = ""
        self.ps_buffer = [" "] * 8
        self.ps_segments = 0
        self.rt_buffer = [" "] * 64
        self.rt_ab = None

        # Temporary notification.
        self.message = None
        self.message_until = 0

        # Initialize tuner settings and tune once during startup.
        self.tuner.set_volume(self.volume)
        self.tuner.set_mute(False)
        self.frequency = self.tuner.set_frequency(self.frequency)
        self.tuned_frequency = self.frequency

        self.rssi = self.tuner.get_rssi()
        self.render_display()

    # ======================================================
    # RDS
    # ======================================================

    def clear_rds(self):
        """Clear RDS data when the requested station changes."""
        self.program_id = None
        self.station = ""
        self.radiotext = ""
        self.ps_buffer = [" "] * 8
        self.ps_segments = 0
        self.rt_buffer = [" "] * 64
        self.rt_ab = None

    @staticmethod
    def rds_char(value):
        """Convert printable basic RDS characters to display text."""
        if 32 <= value <= 126:
            return chr(value)
        return " "

    def decode_rds(self):
        """Decode RDS group 0 (PS) and group 2 (RadioText)."""
        if self.tuner.tuning_state:
            return

        blocks = self.tuner.read_rds()
        if blocks is None:
            return

        block_a, block_b, block_c, block_d = blocks
        group = (block_b >> 12) & 0x0F
        version_b = (block_b >> 11) & 1
        changed = False

        # PI identifies a station. Do not combine fragments from two stations.
        if block_a and block_a != self.program_id:
            self.program_id = block_a
            self.station = ""
            self.radiotext = ""
            self.ps_buffer = [" "] * 8
            self.ps_segments = 0
            self.rt_buffer = [" "] * 64
            self.rt_ab = None
            changed = True

        # Group 0A / 0B: Program Service name (four 2-character segments).
        if group == 0:
            segment = block_b & 0x03
            position = segment * 2

            self.ps_buffer[position] = self.rds_char(block_d >> 8)
            self.ps_buffer[position + 1] = self.rds_char(block_d & 0xFF)
            self.ps_segments |= (1 << segment)

            # Publish PS only after all four segments arrived.
            if self.ps_segments == 0x0F:
                new_station = "".join(self.ps_buffer).strip()
                if new_station != self.station:
                    self.station = new_station
                    changed = True

        # Group 2A / 2B: RadioText.
        elif group == 2:
            ab_flag = (block_b >> 4) & 1

            if self.rt_ab != ab_flag:
                self.rt_ab = ab_flag
                self.rt_buffer = [" "] * 64
                self.radiotext = ""
                changed = True

            segment = block_b & 0x0F

            if version_b == 0:
                position = segment * 4
                values = (
                    block_c >> 8,
                    block_c & 0xFF,
                    block_d >> 8,
                    block_d & 0xFF
                )
            else:
                position = segment * 2
                values = (block_d >> 8, block_d & 0xFF)

            for offset, value in enumerate(values):
                index = position + offset
                if index >= len(self.rt_buffer):
                    continue

                if value == 0x0D:
                    self.rt_buffer[index] = " "
                    for clear_index in range(index + 1, len(self.rt_buffer)):
                        self.rt_buffer[clear_index] = " "
                else:
                    self.rt_buffer[index] = self.rds_char(value)

            new_text = "".join(self.rt_buffer).strip()
            if new_text != self.radiotext:
                self.radiotext = new_text
                changed = True

        if changed:
            self.render_display()

    # ======================================================
    # DISPLAY
    # ======================================================

    def render_display(self):
        """Render current UI state; driver sends only changed SPI bytes."""
        if self.message is not None:
            self.display.show_message(self.message)
        elif self.mode == "VOLUME":
            self.display.show_volume(self.volume)
        elif self.mode == "PRESET":
            self.display.show_presets(
                self.preset_index,
                self.presets.get(self.preset_index)
            )
        else:
            self.display.show_radio(
                self.frequency,
                self.preset_index,
                self.rssi,
                self.station,
                self.radiotext,
                self.muted
            )

    def show_notification(self, message):
        self.message = str(message)
        self.message_until = time.ticks_add(
            time.ticks_ms(), config.NOTIFICATION_DURATION_MS
        )
        self.render_display()

    def check_notification_timeout(self, now):
        if self.message is not None and time.ticks_diff(now, self.message_until) >= 0:
            self.message = None
            self.render_display()

    # ======================================================
    # NON-BLOCKING TUNING
    # ======================================================

    def request_frequency(self, frequency):
        """Queue a requested station without waiting for tuner lock."""
        if frequency == self.frequency:
            return

        self.frequency = frequency
        self.clear_rds()
        self.message = None

        if self.tuner.tuning_state:
            # Keep only the most recent user request while tuning.
            self.pending_frequency = frequency
        elif frequency != self.tuned_frequency:
            try:
                self.tuner.start_tuning(frequency)
            except OSError as error:
                print("Unable to start tuning:", repr(error))
                self.frequency = self.tuned_frequency

        self.render_display()

    def process_tuning(self, now):
        """Poll the tuner state machine briefly; never wait for STC here."""
        if not self.tuner.tuning_state:
            if self.pending_frequency is not None:
                target = self.pending_frequency
                self.pending_frequency = None
                if target != self.tuned_frequency:
                    try:
                        self.tuner.start_tuning(target)
                    except OSError as error:
                        print("Unable to start tuning:", repr(error))
                        self.frequency = self.tuned_frequency
                        self.render_display()
            return

        if time.ticks_diff(now, self.last_tuning_poll) < config.TUNING_POLL_MS:
            return

        self.last_tuning_poll = now

        try:
            completed_frequency = self.tuner.poll_tuning()
        except OSError as error:
            print("Tuning failed:", repr(error))
            self.pending_frequency = None
            self.frequency = self.tuned_frequency
            self.clear_rds()
            self.render_display()
            return

        if completed_frequency is None:
            return

        self.tuned_frequency = completed_frequency

        # If the encoder moved again during tuning, start the newest request.
        if self.pending_frequency is not None:
            target = self.pending_frequency
            self.pending_frequency = None
            if target != self.tuned_frequency:
                try:
                    self.tuner.start_tuning(target)
                except OSError as error:
                    print("Unable to start queued tuning:", repr(error))
                    self.frequency = self.tuned_frequency
                    self.render_display()
            else:
                self.frequency = self.tuned_frequency
                self.render_display()
        else:
            self.frequency = self.tuned_frequency
            self.render_display()

    # ======================================================
    # RADIO CONTROL
    # ======================================================

    def change_frequency(self, amount):
        new_frequency = self.frequency + amount * config.FREQUENCY_STEP
        new_frequency = max(
            config.MIN_FREQUENCY,
            min(config.MAX_FREQUENCY, new_frequency)
        )
        if new_frequency != self.frequency:
            self.request_frequency(new_frequency)

    def change_volume(self, amount):
        new_volume = self.volume + amount
        new_volume = max(
            config.MIN_VOLUME,
            min(config.MAX_VOLUME, new_volume)
        )
        if new_volume == self.volume:
            return

        self.volume = new_volume
        self.tuner.set_volume(self.volume)
        self.show_notification("VOLUME: {}".format(self.volume))

    def change_preset(self, direction):
        count = self.presets.count()
        if count == 0:
            return

        new_index = (self.preset_index + direction) % count
        if new_index == self.preset_index:
            return

        self.preset_index = new_index
        preset_frequency = self.presets.get(self.preset_index)

        if preset_frequency is not None:
            if preset_frequency != self.frequency:
                self.request_frequency(preset_frequency)
            else:
                self.message = None
                self.render_display()
        else:
            # An empty slot is selectable; it does not change the station.
            # If another tune is already running, queue a return to the last
            # confirmed station rather than completing an obsolete selection.
            if self.tuner.tuning_state:
                self.pending_frequency = self.tuned_frequency
                self.frequency = self.tuned_frequency
            else:
                self.pending_frequency = None
                self.frequency = self.tuned_frequency
            self.clear_rds()
            self.message = None
            self.render_display()

    def save_preset(self):
        # Persistent flash saving is intentional project functionality.
        self.presets.set(self.preset_index, self.frequency)

    # ======================================================
    # ROTARY ENCODER
    # ======================================================

    def handle_encoder(self):
        for event, value in self.encoder.update():
            if event == "ROTATE":
                if self.mode == "VOLUME":
                    self.change_volume(value)
                elif self.mode == "PRESET":
                    self.change_preset(value)
                else:
                    self.change_frequency(value)

            elif event == "SINGLE":
                if self.mode == "PRESET":
                    self.save_preset()
                    self.mode = "RADIO"
                    self.show_notification(
                        "SAVED P{}".format(self.preset_index + 1)
                    )
                elif self.mode == "VOLUME":
                    self.mode = "RADIO"
                    self.message = None
                    self.render_display()
                else:
                    self.mode = "VOLUME"
                    self.message = None
                    self.render_display()

            elif event == "DOUBLE":
                self.mode = "RADIO" if self.mode == "PRESET" else "PRESET"
                self.message = None
                self.render_display()

            elif event == "LONG":
                self.muted = not self.muted
                self.tuner.set_mute(self.muted)
                self.show_notification("MUTED" if self.muted else "UNMUTED")

    # ======================================================
    # PERIODIC TUNER DATA POLLING (NOT DISPLAY REFRESH)
    # ======================================================

    def update_status(self, now):
        if time.ticks_diff(now, self.last_rssi_update) >= config.RSSI_UPDATE_MS:
            new_rssi = self.tuner.get_rssi()
            self.last_rssi_update = now
            if new_rssi != self.rssi:
                self.rssi = new_rssi
                self.render_display()

        # Do not interpret old-station RDS while a tune is in progress.
        if (
            not self.tuner.tuning_state and
            time.ticks_diff(now, self.last_rds_update) >= config.RDS_UPDATE_MS
        ):
            self.decode_rds()
            self.last_rds_update = now

        self.check_notification_timeout(now)

    # ======================================================
    # MAIN LOOP
    # ======================================================

    def run(self):
        print("FM Receiver started")
        while True:
            self.handle_encoder()
            now = time.ticks_ms()
            self.process_tuning(now)
            self.update_status(now)
            time.sleep_ms(config.MAIN_LOOP_SLEEP_MS)