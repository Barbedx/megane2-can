# Renault Megane II CAN bus

[Українською](README.uk.md)

What each CAN ID on a Megane II means: speed, rpm, temperatures, fuel, doors, lights, steering and more. For people building a trip computer, and for the AI that helps them. Also what each ECU answers over diagnostics. Reading only, no commands.

The car CAN is on OBD pins 6/14. The radio and the display are not on it: according to the pyren database, their diagnostics is on a separate multimedia CAN, pins 13/12. They do not appear in our recordings from 6/14; 13/12 was not tested on a car.

- [signals.csv](signals.csv): what the car sends by itself, one row per signal
- [diag.csv](diag.csv): what the ECUs tell when asked, one row per parameter
- [ecus.csv](ecus.csv): ECU variants of the Megane II, to find out which one you have
- [megane2-can.xlsx](megane2-can.xlsx): the same three tables with Ukrainian columns
- [SKILL.md](SKILL.md): tells an AI agent how to use the table

## Install as a skill

- **Claude Code:** `git clone https://github.com/Barbedx/megane2-can ~/.claude/skills/renault-megane-2-can`
- **claude.ai:** download the zip from [Releases](https://github.com/Barbedx/megane2-can/releases/latest) and upload it as a skill.
- **Any other AI:** attach `SKILL.md` and the three csv files to the chat.

## How far to trust it

The `status` column says it: `verified` was checked on one car (coupe-cabriolet, phase 1, petrol, manual), `seen` changes in that car's recordings but its meaning was not checked, `matrix` and `ddt` come from Renault's own descriptions only.

## Suggest a row

Open an issue with the ID, byte, mask, meaning, your car (phase, body, engine, gearbox) and a few frames before and after the change. Megane II only. Leave out the VIN, mileage, places and dates.

Table and texts: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [LICENSE](LICENSE) (MIT) covers any code. Not affiliated with Renault. Use at your own risk.
