"""
============================================================
Project: MicroPython FM Receiver 2026
File: nokia5110.py

Description:
Custom Nokia 5110 / PCD8544 SPI display driver.
Renders the radio UI and transmits only changed framebuffer
bytes using differential page/column updates.

Authors: Tarnita Robert, Marchis Daniel, Comsa Danut

Implementation:
Original implementation developed for this project.

Technical References:
- Philips PCD8544 LCD Controller Datasheet
- MicroPython FrameBuffer Documentation
- McAuser MicroPython PCD8544:
  https://github.com/mcauser/micropython-pcd8544
============================================================
"""

from machine import Pin, SPI
import framebuf
import time


class Nokia5110:
    WIDTH = 84
    HEIGHT = 48
    PAGE_COUNT = 6
    MERGE_GAP = 2

    def __init__(self, spi_id, sck_pin, mosi_pin, dc_pin,
                 cs_pin, reset_pin, baudrate=1000000,
                 contrast=0xB8, rotate_180=True):

        self.rotate_180 = rotate_180
        self.spi = SPI(
            spi_id,
            baudrate=baudrate,
            polarity=0,
            phase=0,
            sck=Pin(sck_pin),
            mosi=Pin(mosi_pin)
        )

        self.cs = Pin(cs_pin, Pin.OUT, value=1)
        self.dc = Pin(dc_pin, Pin.OUT, value=0)
        self.reset = Pin(reset_pin, Pin.OUT, value=1)

        self.buffer = bytearray(self.WIDTH * self.HEIGHT // 8)
        self.framebuffer = framebuf.FrameBuffer(
            self.buffer, self.WIDTH, self.HEIGHT, framebuf.MONO_VLSB
        )

        # Invalid initial image forces the first complete framebuffer write.
        self.previous_output = bytearray([0xFF] * len(self.buffer))
        self.last_bytes_sent = 0
        self.last_runs_sent = 0

        self.initialize(contrast)

    def send_command(self, value):
        self.dc.value(0)
        self.cs.value(0)
        self.spi.write(bytes([value]))
        self.cs.value(1)

    def initialize(self, contrast):
        self.reset.value(0)
        time.sleep_ms(20)
        self.reset.value(1)
        time.sleep_ms(20)

        self.send_command(0x21)
        self.send_command(contrast)
        self.send_command(0x04)
        self.send_command(0x14)
        self.send_command(0x20)
        self.send_command(0x0C)
        self.clear()

    def _build_output(self):
        if not self.rotate_180:
            return self.buffer

        output = bytearray(len(self.buffer))
        for x in range(self.WIDTH):
            for y in range(self.HEIGHT):
                if self.framebuffer.pixel(x, y):
                    new_x = self.WIDTH - 1 - x
                    new_y = self.HEIGHT - 1 - y
                    index = (new_y // 8) * self.WIDTH + new_x
                    output[index] |= 1 << (new_y % 8)
        return output

    def _write_data_run(self, page, x_start, data):
        self.cs.value(0)
        self.dc.value(0)
        self.spi.write(bytes((0x40 | page, 0x80 | x_start)))
        self.dc.value(1)
        self.spi.write(data)
        self.cs.value(1)

    def update(self):
        """Transmit changed byte runs only; identical frames cause no I/O."""
        output = self._build_output()
        self.last_bytes_sent = 0
        self.last_runs_sent = 0

        for page in range(self.PAGE_COUNT):
            base = page * self.WIDTH
            x = 0

            while x < self.WIDTH:
                while (
                    x < self.WIDTH and
                    output[base + x] == self.previous_output[base + x]
                ):
                    x += 1

                if x >= self.WIDTH:
                    break

                start = x
                last_changed = x
                x += 1

                while x < self.WIDTH:
                    current = base + x
                    if output[current] != self.previous_output[current]:
                        last_changed = x
                        x += 1
                    elif (x - last_changed) <= self.MERGE_GAP:
                        x += 1
                    else:
                        break

                end = last_changed + 1
                data = bytes(output[base + start:base + end])
                self._write_data_run(page, start, data)
                self.previous_output[base + start:base + end] = data

                self.last_bytes_sent += len(data)
                self.last_runs_sent += 1

        return self.last_bytes_sent

    def clear(self):
        self.framebuffer.fill(0)
        self.update()

    def show_message(self, message):
        fb = self.framebuffer
        fb.fill(0)
        message = str(message)[:10]
        x = max(0, (self.WIDTH - len(message) * 8) // 2)
        fb.text(message, x, 20, 1)
        self.update()

    def show_radio(self, frequency, preset_index, rssi,
                   station="", radiotext="", muted=False):
        """Main page: preset and frequency, RDS, numeric RSSI and bars."""
        fb = self.framebuffer
        fb.fill(0)

        fb.text("P{}".format(preset_index + 1), 0, 0, 1)
        frequency_text = "{}.{}MHz".format(frequency // 10, frequency % 10)
        fb.text(frequency_text, self.WIDTH - len(frequency_text) * 8, 0, 1)
        fb.hline(0, 10, self.WIDTH, 1)

        station = str(station).strip()
        if muted:
            fb.text("MUTED", 0, 17, 1)
        elif station:
            fb.text(station[:8], 0, 17, 1)
        else:
            fb.text("NO RDS", 0, 17, 1)

        if radiotext and not muted:
            fb.text(str(radiotext)[:10], 0, 28, 1)

        # Keep numeric RSSI separate from three level bars.
        fb.text("RSSI:{}".format(rssi), 0, 39, 1)
        if rssi >= 15:
            fb.fill_rect(66, 43, 4, 4, 1)
        if rssi >= 30:
            fb.fill_rect(72, 41, 4, 6, 1)
        if rssi >= 45:
            fb.fill_rect(78, 39, 4, 8, 1)

        self.update()

    def show_volume(self, volume):
        fb = self.framebuffer
        fb.fill(0)
        fb.text("VOLUME", 0, 0, 1)
        fb.hline(0, 10, self.WIDTH, 1)
        value = "VOL: {}".format(volume)
        x = (self.WIDTH - len(value) * 8) // 2
        fb.text(value, x, 23, 1)
        self.update()

    def show_presets(self, preset_index, frequency):
        fb = self.framebuffer
        fb.fill(0)
        fb.text("PRESET", 0, 0, 1)
        fb.text("MODE", 50, 0, 1)
        fb.hline(0, 10, self.WIDTH, 1)
        fb.text("P{}".format(preset_index + 1), 0, 19, 1)

        if frequency is None:
            fb.text("EMPTY", 20, 19, 1)
        else:
            value = "{}.{}MHz".format(frequency // 10, frequency % 10)
            fb.text(value, 20, 19, 1)

        fb.text("CLICK SAVE", 0, 37, 1)
        self.update()
