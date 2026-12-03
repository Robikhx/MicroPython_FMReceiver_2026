"""
============================================================
Project: MicroPython FM Receiver 2026
File: presets.py

Description:
Manages station presets stored persistently in presets.json.

Authors: Tarnita Robert, Marchis Daniel, Comsa Danut

Implementation:
Original implementation developed for this project.
Uses MicroPython JSON and file handling.

Technical References:
- MicroPython JSON Documentation
- MicroPython File I/O Documentation
============================================================
"""

import json


class PresetManager:
    def __init__(self, filename, defaults):
        self.filename = filename
        self.presets = list(defaults)
        self.load()

    def load(self):
        try:
            with open(self.filename, "r") as file:
                saved = json.load(file)

            if isinstance(saved, list) and len(saved) == len(self.presets):
                self.presets = saved
        except (OSError, ValueError):
            # First run: initialize persistent storage from config.py.
            self.save()

    def save(self):
        with open(self.filename, "w") as file:
            json.dump(self.presets, file)

    def set(self, index, frequency):
        if index < 0 or index >= len(self.presets):
            return False

        frequency = int(frequency)
        if self.presets[index] == frequency:
            return False

        self.presets[index] = frequency
        self.save()
        return True

    def get(self, index):
        if index < 0 or index >= len(self.presets):
            return None
        return self.presets[index]

    def count(self):
        return len(self.presets)
