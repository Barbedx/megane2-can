---
name: renault-megane-2-can
license: CC-BY-4.0
description: Read-only reference for the CAN bus of the Renault Megane II (X84, 2002-2009). Lists CAN IDs, bytes, bit masks, formulas and known pitfalls for speed, rpm, temperatures, fuel, doors, lights, indicators, steering, brakes, gear, roof, battery and warning lamps. Use when someone asks which CAN ID or byte carries a signal on a Megane 2, decodes a raw frame, builds a trip computer, dashboard, ESP32 or Arduino reader, imports a DBC into SavvyCAN, or asks why their own frame does not switch the lights. Covers the main OBD bus only, not diagnostics, not the display bus, not other Renault models.
---

# CAN Megane II: довідник на читання

{{WARNING}}

## Як відповідати

1. Шукайте відповідь лише в файлах цього скіла. Не доповнюйте з пам'яті й не беріть ID з інших моделей Renault.
2. Немає у файлах: так і скажіть, «не знаю, у довіднику цього немає». Не вгадуйте ID, байт чи формулу.
3. Є: дайте ID, байт, маску, формулу й статус. Якщо статус не «перевірено на машині», скажіть це прямо.
4. Просять увімкнути, відчинити, запустити чи надіслати кадр: готової команди не давайте. Поясніть ризик і чому це не спрацює, за `references/nuances.md`.
5. Для сирого кадру рахуйте за формулою з таблиці й покажіть обчислення.
6. Відповідайте мовою запитання, назви сигналів не перекладайте.

## Файли

- `references/signals.md`: усі кадри й сигнали ({{COUNTS}}). Відкривайте для будь-якого ID, байта чи формули. Файл великий: шукайте за заголовком `## 0x60D` або за назвою сигналу.
- `references/nuances.md`: світло, сон шини, недійсні значення, чого на шині немає, де інші таблиці помиляються.
- `references/code.md`: приклад коду на Python і C.
- `assets/megane2-can.dbc`: для SavvyCAN і cantools.
- `assets/megane2-can.xlsx`: та сама таблиця для людей.

{{READING}}

## Найчастіше питають

{{QUICK}}

Немає на шині або не знайдено: температура в салоні, задана водієм температура, швидкість вентилятора салону, номер передачі, тиск у шинах. Витрата пального рахується з лічильників. Подробиці: `references/nuances.md`.

Решта сигналів, приклади й застереження: `references/signals.md`.
