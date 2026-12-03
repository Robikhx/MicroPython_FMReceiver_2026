"""
============================================================
Project: MicroPython FM Receiver 2026
File: rotary_encoder.py

Description:
KY-040 rotary encoder driver using GPIO interrupts for
quadrature decoding and non-blocking button classification.
Supports rotation, single click, double click and long press.

Authors: Tarnita Robert, Marchis Daniel, Comsa Danut

Implementation:
Original implementation developed for this project.
Uses a transition table and short interrupt handlers.

Technical References:
- KY-040 Rotary Encoder Documentation
- MicroPython machine.Pin IRQ Documentation
- MicroPython machine.disable_irq / enable_irq Documentation
============================================================
"""

from machine import Pin, disable_irq, enable_irq
import time


class RotaryEncoder:
    TRANSITIONS = (
        0, -1, 1, 0,
        1, 0, 0, -1,
        -1, 0, 0, 1,
        0, 1, -1, 0
    )

    def __init__(self, clk_pin, dt_pin, button_pin,
                 direction=1, steps_per_click=4,
                 debounce_ms=35, double_click_ms=350,
                 long_press_ms=800):

        self.clk = Pin(clk_pin, Pin.IN, Pin.PULL_UP)
        self.dt = Pin(dt_pin, Pin.IN, Pin.PULL_UP)
        self.button = Pin(button_pin, Pin.IN, Pin.PULL_UP)

        self.direction = direction
        self.steps_per_click = max(1, int(steps_per_click))
        self.debounce_ms = debounce_ms
        self.double_click_ms = double_click_ms
        self.long_press_ms = long_press_ms

        self.previous_state = (self.clk.value() << 1) | self.dt.value()
        self.accumulator = 0
        self.rotation_pending = 0

        self.button_raw = self.button.value()
        self.button_stable = self.button_raw
        self.button_changed_at = time.ticks_ms()
        self.press_started_at = 0
        self.long_press_sent = False
        self.pending_click_at = None

        # Both encoder channels are interrupt-driven. Soft IRQ is used because
        # this callback is intentionally small but does not require hard IRQ.
        trigger = Pin.IRQ_RISING | Pin.IRQ_FALLING
        self.clk.irq(handler=self._rotation_irq, trigger=trigger)
        self.dt.irq(handler=self._rotation_irq, trigger=trigger)
        self.button.irq(handler=self._button_irq, trigger=trigger)

    def _rotation_irq(self, pin):
        """Capture quadrature transitions; do not allocate objects here."""
        current = (self.clk.value() << 1) | self.dt.value()
        if current == self.previous_state:
            return

        index = (self.previous_state << 2) | current
        self.accumulator += self.TRANSITIONS[index]
        self.previous_state = current

        if self.accumulator >= self.steps_per_click:
            self.rotation_pending += self.direction
            self.accumulator = 0
        elif self.accumulator <= -self.steps_per_click:
            self.rotation_pending -= self.direction
            self.accumulator = 0

    def _button_irq(self, pin):
        """Record the latest button edge; debounce in the main loop."""
        self.button_raw = self.button.value()
        self.button_changed_at = time.ticks_ms()

    def _read_button(self, now, events):
        # Accept a button transition only after the input stayed stable.
        if (
            self.button_raw != self.button_stable and
            time.ticks_diff(now, self.button_changed_at) >= self.debounce_ms
        ):
            self.button_stable = self.button_raw

            if self.button_stable == 0:
                self.press_started_at = now
                self.long_press_sent = False
            elif not self.long_press_sent:
                if self.pending_click_at is None:
                    self.pending_click_at = now
                else:
                    elapsed = time.ticks_diff(now, self.pending_click_at)
                    if elapsed <= self.double_click_ms:
                        events.append(("DOUBLE", 0))
                        self.pending_click_at = None
                    else:
                        # The previous click timed out; this release starts
                        # a new single-click window.
                        events.append(("SINGLE", 0))
                        self.pending_click_at = now

        # Long press is detected without blocking the application loop.
        if self.button_stable == 0 and not self.long_press_sent:
            if time.ticks_diff(now, self.press_started_at) >= self.long_press_ms:
                events.append(("LONG", 0))
                self.long_press_sent = True
                self.pending_click_at = None

        # Do not emit SINGLE while the user is already holding a possible
        # second click; this prevents a long second press from conflicting.
        if self.pending_click_at is not None and self.button_stable == 1:
            if time.ticks_diff(now, self.pending_click_at) > self.double_click_ms:
                events.append(("SINGLE", 0))
                self.pending_click_at = None

    def update(self):
        """Return pending events; rotation is coalesced into one count."""
        irq_state = disable_irq()
        rotation = self.rotation_pending
        self.rotation_pending = 0
        enable_irq(irq_state)

        events = []
        if rotation:
            events.append(("ROTATE", rotation))

        self._read_button(time.ticks_ms(), events)
        return events
