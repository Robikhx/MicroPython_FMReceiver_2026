# 1. Problem Statement & Solution Summary

## Problem Statement

Standard analog FM receivers lack precise digital frequency control, visual feedback, signal quality metrics, and preset station management. Furthermore, building compact embedded digital receivers requires tight timing coordination between real-time input devices (rotary encoders), I2C tuner ICs, and SPI visual displays without audio output degradation or UI lag.

## Solution

This project implements a fully digital FM radio receiver using the **Raspberry Pi Pico (RP2040)** running MicroPython. The system features:

- **Digital Tuning & RDS:** Real-time frequency control via an I2C-controlled **Si4703 FM tuner module**, capable of reading Signal Strength (RSSI) and RDS station text.
- **User Interface:** A low-power **Nokia 5110 LCD screen** (PCD8544 controller via SPI) displaying tuning frequency, RSSI bar
- **Input Control:** A **KY-040 Rotary Encoder** utilizing hardware interrupts for smooth frequency stepping and button-activated preset switching.
- **Isolated Audio:** Audio output is tapped directly from the Si4703 3.5mm jack into headphones or an external powered amplifier.

## Radio Data System (RDS)

The **Radio Data System (RDS)** is a standard that allows small amounts of digital information to be transmitted alongside the audio signal of an FM radio broadcast. It lets compatible receivers display information about the station or programme without interrupting the audio. Depending on the broadcaster, RDS can carry details such as the station name, programme information, radio text, and other service data.

<p align="center">
  <img src="images/block_diagram.png" width="650" alt="System Block Diagram"><br>
  <em>Figure 1: High-level hardware and communication bus block diagram of the Micropico FM Receiver.</em>
</p>

---

