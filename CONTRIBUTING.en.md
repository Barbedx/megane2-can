# How to add a signal

[Українською](CONTRIBUTING.md)

**Not a git user?** Open Issues → New issue → “New signal or mistake” and fill in the form. That is enough.

**Git user:**

1. Add a row to `data/signals.csv`. If the ID is new, add it to `data/frames.csv` first.
2. Set the status to `reported`. The repository owner changes it after checking.
3. Run `python tools/check.py`. It finds duplicates, bits already in use and fields outside the frame.
4. Send a pull request. Leave `download/` and `skill/` alone, the owner rebuilds them.

## Row fields

| Field | What to write |
|---|---|
| `id` | `0x60D` |
| `name` | Latin letters, no spaces: `DoorFLOpen` |
| `byte` | first byte, counted from 0 |
| `length` | how many bytes the field spans |
| `mask` | which bits: `0x08`, or `0xFFFF` for two bytes |
| `factor`, `offset` | value = raw × factor + offset. No formula: `1` and `0` |
| `unit` | `км/год`, `°C`… or empty |
| `values` | `0=off/вимкнено; 1=on/працює`, English alone is fine, or empty |
| `no_value` | the raw number meaning “no data”, if you know it |
| `what` | one sentence, Ukrainian or English |
| `status` | `reported` |
| `evidence` | how you checked |
| `note` | a caveat, if any |
| `example` | one whole frame: `06 1E 18 00 28 76 0F 00` |
| `found_by` | nickname, optional |
| `car` | phase, body, year, engine, gearbox |
| `proof` | log excerpt: what you did and how the frame changed |

`reported` rows need `car` and proof: `example` or `proof`.

## What counts as good proof

Repeat one action a few times and show the frame before and after. For example: “opened the door three times, `data[0]` went 00 → 08 each time”.

## Please do not send

- VIN, mileage, number plate, places or dates of trips. Frames 0x5C5 and 0x715 carry the mileage: replace it with zeros.
- Commands that switch or start something, and anything about the immobiliser or the steering lock.
- Pages from Renault documents. Describe in your own words what you saw on the car.

By sending a contribution you agree to CC BY 4.0 for data and MIT for code.
