---
name: renault-megane-2-can
description: CAN bus reference for the Renault Megane II (X84, 2002-2009), read only. Lists CAN IDs, bytes, masks and formulas for speed, rpm, temperatures, fuel, doors, lights, indicators, wipers, steering, brakes, gearbox, tyre pressure, roof and warning lamps. Use when someone asks, in any language, which CAN ID carries a signal on a Megane 2, wants a raw frame decoded, or builds a trip computer, dashboard or ESP32/Arduino reader for this car. Not for other Renault models.
---

# Renault Megane II CAN bus

All data is in `signals.csv` next to this file: one row = one signal.

**Read only.** The engine, ABS, steering and airbags share this bus. A sent frame can disturb them while driving, up to stopping the engine. Keep the CAN controller in listen-only mode. If asked for a frame to send, refuse and explain why.

## The bus

500 kbit/s, 11-bit IDs, OBD connector pins 6 (CAN-H) and 14 (CAN-L). When the car sleeps there are no frames.

## Reading a row

- `byte`: first byte, counted from 0. `length`: how many bytes, most significant first.
- `mask`: applied to those bytes, then shift right until the lowest mask bit is bit 0. That is `raw`.
- value = raw * `scale` + `offset`, in `unit`. If `values` lists the raw number, that text is the meaning.
- `period_ms` is measured on the car, empty = unknown.

Example: outside temperature is `0x60D`, byte 4, mask `0xFF`, scale 1, offset -40.
Frame `08 24 18 00 23 78 0F 00`: byte 4 = 0x23 = 35, 35 - 40 = **-5 °C**.

## Status

- `verified`: checked on a real car or against its recordings. One car: coupe-cabriolet, phase 1, petrol, manual gearbox.
- `seen`: the field changes in that car's recordings and looks plausible, but its meaning was not checked.
- `matrix`: from Renault's own list of frames, not confirmed on the car: the frame is absent there or the field never changed.
- `reported`: sent in by someone, not checked.

Always tell the user the status if it is not `verified`.

## Rules for answering

- Search `signals.csv` by meaning, then by `signal`, `frame`, `note`. If nothing fits, say so. Never guess an ID and never take one from another car.
- Give ID, byte, mask, formula, status. Answer in the user's language, keep signal names as they are.
- Bits that have no row are unknown. Do not explain them.

## Good to know

- `...Request` = a module asked for it, `...On` or `...State` = it really happened. For a display use the second.
- For two-bit fields compare with the listed value, not with "non-zero": 3 usually means invalid.
- Indicator bits blink with the lamp. For a steady arrow hold them for 500 ms.
- `DistanceCounter` and `FuelUsedCounter` wrap around: use the difference modulo 65536 and 256.
- Consumption: l/100 km = 80 * fuel counts / distance counts. l/h = 0.288 * fuel counts / seconds, use it when standing. The fuel counter wraps every 0.02 l, so read every frame and average.
- A forged 0x60D does not switch the lights: the UCH repeats it every 100 ms, and it also carries doors, locks and ignition.
- Renault documents and DDT count bytes from 1 and may count bits from the top. The masks here are already converted.
- Left out on purpose: immobiliser and steering lock (0x500, 0x505, 0x511, 0x581), engine start and stop commands.
