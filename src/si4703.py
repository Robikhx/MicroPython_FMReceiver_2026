"""
============================================================
Project: MicroPython FM Receiver 2026
File: si4703.py

Description:
MicroPython driver for the Si4703 FM tuner. Handles I2C,
initialization, tuning, volume, mute, RSSI and RDS reads.
Runtime tuning uses a non-blocking state machine.

Authors: Tarnita Robert, Marchis Daniel, Comsa Danut

Implementation:
Original implementation developed for this project.

Technical References:
- Silicon Labs Si4703 Datasheet
- Silicon Labs AN230 Programming Guide
- Silicon Labs AN243: Using RDS/RBDS with the Si4703
- SparkFun Si4703 Arduino Library:
  https://github.com/sparkfun/SparkFun_Si4703_Arduino_Library
============================================================
"""

from machine import Pin, I2C
import time


class Si4703:
    ADDRESS = 0x10
    MIN_FREQUENCY = 875
    MAX_FREQUENCY = 1080
    FREQUENCY_BASE = 875
    TUNE_BIT = 1 << 15
    STC_BIT = 1 << 14
    RDSR_BIT = 1 << 15

    def __init__(self, sda_pin, scl_pin, reset_pin,
                 i2c_id=0, i2c_frequency=100000,
                 address=0x10, tuning_timeout_ms=1500):

        self.address = address
        self.tuning_timeout_ms = tuning_timeout_ms
        self.registers = [0] * 16
        self.volume = 4
        self.muted = False

        self.tuning_state = 0       # 0=idle, 1=wait STC, 2=wait STC clear
        self.tuning_started = 0
        self.tuning_target = None

        # Required Si4703 reset sequence: SDA low while RESET is low.
        reset = Pin(reset_pin, Pin.OUT, value=0)
        sda = Pin(sda_pin, Pin.OUT, value=0)
        time.sleep_ms(100)
        reset.value(1)
        time.sleep_ms(10)
        sda.init(Pin.IN)
        time.sleep_ms(10)

        self.i2c = I2C(
            i2c_id,
            sda=Pin(sda_pin),
            scl=Pin(scl_pin),
            freq=i2c_frequency
        )

        if self.address not in self.i2c.scan():
            raise OSError("Si4703 not found at I2C address 0x10")

        self.read_registers()

        # Enable the internal crystal oscillator.
        self.registers[0x07] = 0x8100
        self.write_registers()
        time.sleep_ms(500)

        # Enable receiver and unmute.
        self.registers[0x02] = 0x4001
        self.write_registers()
        time.sleep_ms(110)
        self.read_registers()

        # Enable RDS and 50 us de-emphasis. RDSM remains 0 (standard mode),
        # so the Si4703 only signals RDSR for groups it could correct.
        self.registers[0x04] |= (1 << 12) | (1 << 11)

        # 100 kHz spacing and initial volume.
        self.registers[0x05] &= ~0x00FF
        self.registers[0x05] |= (1 << 4) | (self.volume & 0x0F)
        self.write_registers()

    def read_registers(self):
        """Read all 16 registers for setup and tuner configuration writes."""
        data = self.i2c.readfrom(self.address, 32)
        for index in range(16):
            address = (0x0A + index) & 0x0F
            self.registers[address] = (
                (data[2 * index] << 8) | data[2 * index + 1]
            )

    def write_registers(self):
        """Write writable registers 0x02 through 0x07."""
        data = bytearray(12)
        for index in range(6):
            value = self.registers[0x02 + index]
            data[2 * index] = (value >> 8) & 0xFF
            data[2 * index + 1] = value & 0xFF
        self.i2c.writeto(self.address, data)

    def _read_status(self):
        """Read only STATUSRSSI (register 0x0A)."""
        data = self.i2c.readfrom(self.address, 2)
        status = (data[0] << 8) | data[1]
        self.registers[0x0A] = status
        return status

    def start_tuning(self, frequency):
        """Start tuning and return immediately; poll_tuning() completes it."""
        frequency = int(frequency)
        if not self.MIN_FREQUENCY <= frequency <= self.MAX_FREQUENCY:
            raise ValueError("Frequency must be between 87.5 and 108.0 MHz")
        if self.tuning_state:
            raise RuntimeError("A tuning operation is already in progress")

        channel = frequency - self.FREQUENCY_BASE
        self.read_registers()
        self.registers[0x03] &= ~(self.TUNE_BIT | 0x03FF)
        self.registers[0x03] |= channel | self.TUNE_BIT
        self.write_registers()

        self.tuning_target = frequency
        self.tuning_started = time.ticks_ms()
        self.tuning_state = 1

    def poll_tuning(self):
        """Advance tuning by one status read; return frequency when complete."""
        if not self.tuning_state:
            return None

        now = time.ticks_ms()
        if time.ticks_diff(now, self.tuning_started) > self.tuning_timeout_ms:
            self.registers[0x03] &= ~self.TUNE_BIT
            self.write_registers()
            self.tuning_state = 0
            self.tuning_target = None
            raise OSError("Si4703 tuning timeout")

        status = self._read_status()

        if self.tuning_state == 1:
            if status & self.STC_BIT:
                # Clear TUNE after STC is asserted.
                self.registers[0x03] &= ~self.TUNE_BIT
                self.write_registers()
                self.tuning_state = 2
            return None

        if self.tuning_state == 2 and not (status & self.STC_BIT):
            # READCHAN follows STATUSRSSI in the I2C read sequence.
            data = self.i2c.readfrom(self.address, 4)
            read_channel = (data[2] << 8) | data[3]
            self.registers[0x0A] = status
            self.registers[0x0B] = read_channel

            actual_frequency = self.FREQUENCY_BASE + (read_channel & 0x03FF)
            self.tuning_state = 0
            self.tuning_target = None
            return actual_frequency

        return None

    def set_frequency(self, frequency):
        """Blocking compatibility helper, intended for startup/tests only."""
        self.start_tuning(frequency)
        result = None
        while result is None:
            result = self.poll_tuning()
            if result is None:
                time.sleep_ms(5)
        return result

    def set_volume(self, volume):
        volume = max(0, min(15, int(volume)))
        if volume == self.volume:
            return

        self.volume = volume
        self.read_registers()
        self.registers[0x05] = (
            (self.registers[0x05] & ~0x000F) | volume
        )
        self.write_registers()

    def set_mute(self, mute):
        mute = bool(mute)
        if mute == self.muted:
            return

        self.muted = mute
        self.read_registers()
        if mute:
            self.registers[0x02] &= ~(1 << 14)  # DMUTE = 0
        else:
            self.registers[0x02] |= (1 << 14)   # DMUTE = 1
        self.write_registers()

    def get_rssi(self):
        """Read only STATUSRSSI (2 bytes), then return RSSI[7:0]."""
        status = self._read_status()
        return status & 0x00FF

    def read_rds(self):
        """Read one available RDS group, or return None if RDSR is clear."""
        data = self.i2c.readfrom(self.address, 12)
        for index in range(6):
            address = 0x0A + index
            self.registers[address] = (
                (data[2 * index] << 8) | data[2 * index + 1]
            )

        if not (self.registers[0x0A] & self.RDSR_BIT):
            return None

        return (
            self.registers[0x0C],
            self.registers[0x0D],
            self.registers[0x0E],
            self.registers[0x0F]
        )
