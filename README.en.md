# Megane II CAN: what each ID means

[Українською](README.md)

Frames and signals on the main CAN bus of the Renault Megane II: speed, rpm, temperatures, fuel, doors, lights, steering, roof and more. Made for people building their own trip computer.

> **For reading the bus only.** There are deliberately no commands to switch or start anything: the engine, ABS and power steering share this bus. Put your CAN controller in listen-only mode.

## What to download

| File | Use |
|---|---|
| [megane2-can.xlsx](download/megane2-can.xlsx) | browse signals, frames and pitfalls |
| [megane2-can.dbc](download/megane2-can.dbc) | import into SavvyCAN and similar tools |
| [renault-megane-2-can.zip](download/renault-megane-2-can.zip) | skill for Claude |
| [megane2-can.md](download/megane2-can.md) | one file for any other AI: attach it to the chat |

Signal names and the DBC are in English. Descriptions are in Ukrainian; an AI will translate them for you.

## Installing the skill

- **claude.ai:** Plugins → Add → Upload plugin, then pick the zip. In the older menu: Customize → Skills → + → Upload a skill. Code execution must be on (Settings → Capabilities).
- **Claude Code:** unzip into `~/.claude/skills/` so that you get `~/.claude/skills/renault-megane-2-can/SKILL.md`.

## How far to trust it

| In the table | Meaning |
|---|---|
| перевірено на машині (`verified`) | checked on one Megane II: phase 1, coupe-cabriolet, petrol, manual |
| з матриці, на машині не перевірено (`matrix`) | field position known from a manufacturer document, not confirmed on the car |
| припущення (`assumption`) | from someone else's table, or a guess |
| повідомили, не перевірено (`reported`) | sent in by another person |

Bytes are counted from 0, bits from 0 at the least significant end, and every row gives a mask. Renault documents count bytes from 1 and bits from the most significant end.

Your car may differ. Found something new or wrong: [how to add a signal](CONTRIBUTING.en.md).

## Building

The only source is `data/signals.csv`, `data/frames.csv` and `data/nuances.md`. Everything else is generated, do not edit it by hand:

```
pip install -r requirements.txt
python tools/build.py
```

## Licence

Code: MIT ([LICENSE](LICENSE)). Table and texts: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), so use it freely and credit the source. Not affiliated with Renault; names belong to their owners. Use at your own risk.
