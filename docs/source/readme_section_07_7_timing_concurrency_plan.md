# 7. Timing & Concurrency Plan

The firmware uses a short main loop together with GPIO interrupts for encoder input. It does not use a separate real-time task scheduler: interrupt callbacks capture input transitions, while the main loop processes events, advances tuner operations, and checks status at configured intervals.

| Activity | Execution Mechanism | Interval / Trigger | Behavior |
| :--- | :--- | :--- | :--- |
| **Encoder Decoding** | GPIO interrupts on CLK and DT | On each rising or falling edge | Captures quadrature transitions; accumulated rotation is read by the main loop. |
| **Button Handling** | GPIO edge interrupt + main-loop processing | 35 ms debounce; 350 ms double-click window; 800 ms long-press threshold | Classifies stable button input as `SINGLE`, `DOUBLE`, or `LONG` without waiting inside the interrupt callback. |
| **Main Application Loop** | Continuous loop with a short sleep | 1 ms sleep per iteration | Processes encoder events, advances tuning, updates status, and checks notification timeouts. |
| **Frequency Tuning** | Non-blocking Si4703 state machine | Tuning state checked every 10 ms; 1500 ms timeout | Starts tuning and polls the Si4703 status until the tuning operation completes or times out, without waiting in a blocking delay loop. |
| **RSSI Update** | Periodic I2C polling | Every 500 ms | Reads signal strength and redraws the interface only when the RSSI value changes. |
| **RDS Update** | Periodic I2C polling | Every 30 ms, when tuning is not in progress | Reads and decodes available RDS data, including Program Service and RadioText information. |
| **Display Update** | Event-driven rendering with differential SPI transfer | When displayed state changes | Redraws the relevant screen and transmits changed framebuffer data ranges. Identical frames do not generate display data transfers. |
| **Preset Storage** | File write through `PresetManager` | On a single click while in PRESET mode | Writes the selected frequency to `presets.json` on the Pico filesystem. This is a synchronous file operation, not an asynchronous background task. |

---

