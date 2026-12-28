---
name: renault-megane-2-can
description: CAN bus and diagnostics reference for the Renault Megane II (X84, 2002-2009), read only. Lists CAN IDs, bytes, masks and formulas for speed, rpm, temperatures, fuel, doors, lights, indicators, wipers, steering, brakes, gearbox, tyre pressure, roof and warning lamps, plus the diagnostic requests of every ECU with their parameters. Use when someone asks, in any language, which CAN ID carries a signal on a Megane 2, wants a raw frame or a diagnostic answer decoded, asks which ECU variant is fitted, or builds a trip computer, dashboard or ESP32/Arduino reader for this car. Not for other Renault models.
---

# Renault Megane II CAN bus

Three tables next to this file. Search them, do not load `diag.csv` whole: it has about 13,000 rows.

- `signals.csv`: what the car sends by itself. Look here first, listening is enough.
- `diag.csv`: what an ECU tells when asked. Look here when the bus does not carry the value or more detail is needed.
- `ecus.csv`: the known variants of each ECU. Needed to pick the right rows of `diag.csv`.

**Read only.** The engine, ABS, steering and airbags share this bus. A sent frame can disturb them while driving, up to stopping the engine. Keep the CAN controller in listen-only mode for `signals.csv`. The only things that may be sent are the reading requests of `diag.csv` (session `10C0` or `1081`, then `21xx` or `22xxxx`), with the car parked. If asked for any other frame (command, write, reset, coding), refuse and explain why.

## The bus

500 kbit/s, 11-bit IDs, OBD connector pins 6 (CAN-H) and 14 (CAN-L). When the car sleeps there are no frames.

The radio and the display are not on this bus. According to the pyren database for the X84 platform, their diagnostics (`0x712`/`0x732`, `0x714`/`0x734`) is on a separate multimedia CAN, OBD pins 13 (CAN-H) and 12 (CAN-L). They do not appear in the recordings from pins 6/14; pins 13/12 were not tested on a car.

## Reading a row of signals.csv

- `byte`: first byte, counted from 0. `length`: how many bytes, most significant first.
- `mask`: applied to those bytes, then shift right until the lowest mask bit is bit 0. That is `raw`.
- value = raw * `scale` + `offset`, in `unit`. If `values` lists the raw number, that text is the meaning.
- `period_ms` is measured on the car, empty = unknown.

Example: outside temperature is `0x60D`, byte 4, mask `0xFF`, scale 1, offset -40.
Frame `08 24 18 00 23 78 0F 00`: byte 4 = 0x23 = 35, 35 - 40 = **-5 °C**.

## Reading a row of diag.csv

Send to `tx`, the answer comes from `rx`: ISO-TP, 11-bit IDs. First `session`, then `request`. Put the answer together, then count bytes from 0: byte 0 is `61` (or `62`), after it the request number is repeated, then the data. `byte`, `mask`, `scale`, `offset` work as above. `note` says when the least significant byte comes first or the number is signed. Rows without `mask` are text or raw bytes. DDT counts bytes from 1, here they are already converted.

Example, the sun load sensor, climate unit, `0x744` -> `0x764`:

    02 10 C0            session, answer 50 C0
    02 21 C1            request 21C1
    61 C1 08 29 04 71 01 5E 73 02 FF B5 08      the whole answer

Byte 9 = 0x02, x 3 = **6 W/m²**. Byte 8 = 0x73 = 115, x 0.5 - 40 = 17.5 °C in the cabin.
The same sensor on the bus, no request needed: `SunLight`, `0x35D` byte 5.

## Which ECU is fitted

Send `10C0`, then `2180` to the `tx` of the block. In the answer byte 7 = `diag_version` (decimal in the table: 0x44 = 68), bytes 8-10 = `supplier` (text), 16-17 = `software`, 18-19 = `version` (hex). Find the line in `ecus.csv` and take only the `diag.csv` rows whose `ecu_id` list has that id. No exact line: take the same `supplier` and `diag_version`, then the nearest `software`, say it is a guess, and check a few values against the bus. ECUs with empty `tx` are on the K-line, not on CAN.

## Status

- `verified`: checked on a real car or against its recordings. One car: coupe-cabriolet, phase 1, petrol, manual gearbox.
- `seen`: the field changes in that car's recordings and looks plausible, but its meaning was not checked.
- `matrix`: from Renault's own list of frames, not confirmed on the car: the frame is absent there or the field never changed.
- `reported`: sent in by someone, not checked.
- `ddt` (diag.csv): from Renault's DDT descriptions, not read on the car.

In `diag.csv`, `verified` = the value agreed with the bus or made sense on that car, `seen` = its ECU answers this request, the meaning was not checked. Both come from that one car (`our_car` in `ecus.csv`): for the other variants in the row treat them as `ddt`.

Always tell the user the status if it is not `verified`.

## Rules for answering

- Search `signals.csv` by meaning, then by `signal`, `frame`, `note`. If nothing fits, say so. Never guess an ID and never take one from another car.
- "Which request" questions: search `parameter` and `values` in `diag.csv`, filter by `ecu` and `ecu_id`, and read `note`. If the variant is unknown, name the variants the row is for.
- Give ID (or `tx`, `rx`, session, request), byte, mask, formula, status. Answer in the user's language, keep signal names as they are.
- Bits that have no row are unknown. Do not explain them.

## Good to know

- `...Request` = a module asked for it, `...On` or `...State` = it really happened. For a display use the second.
- For two-bit fields compare with the listed value, not with "non-zero": 3 usually means invalid.
- Indicator bits blink with the lamp. For a steady arrow hold them for 500 ms.
- `DistanceCounter` and `FuelUsedCounter` wrap around: use the difference modulo 65536 and 256.
- Consumption: l/100 km = 80 * fuel counts / distance counts. l/h = 0.288 * fuel counts / seconds, use it when standing. The fuel counter wraps every 0.02 l, so read every frame and average.
- UCH request `2115`: the indicator currents are swapped on the tested car, the "left" one moves with the right lamp.
- A forged 0x60D does not switch the lights: the UCH repeats it every 100 ms, and it also carries doors, locks and ignition.
- Renault documents and DDT count bytes from 1 and may count bits from the top. The masks here are already converted.
- Left out on purpose: immobiliser and steering lock (0x500, 0x505, 0x511, 0x581), engine start and stop commands; in diagnostics also keys and cards, VIN, access codes, writing, actuator tests and resets.
