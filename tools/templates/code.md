# Приклад коду

Код лише читає. CAN-контролер ставте в режим «тільки слухати».

## Python

```python
def field(data, byte, length, mask):
    """Сире число з кадру: байти, маска, зсув до нульового біта."""
    word = int.from_bytes(data[byte:byte + length], "big") & mask
    return word // (mask & -mask)

def decode(can_id, data):
    if can_id == 0x354:
        return {"speed_kmh": field(data, 0, 2, 0xFFFF) * 0.01}
    if can_id == 0x181:
        return {"rpm": field(data, 0, 2, 0xFFFF) * 0.125}
    if can_id == 0x551 and data[0] != 0xFF:              # 0xFF = немає даних
        return {"coolant_c": data[0] - 40}
    if can_id == 0x60D:
        return {"door_fl": field(data, 0, 1, 0x08) == 1,
                "reverse": field(data, 6, 1, 0x30) == 1}  # 2 і 3 = недійсне
    return {}

print(decode(0x354, bytes.fromhex("13 88 00 00 00 00 00 00")))  # {'speed_kmh': 50.0}
```

Стрілка поворотника, що не мерехтить (`now` у мілісекундах):

```python
if data[1] & 0x20:            # кадр 0x60D, лівий
    left_seen = now
left_on = now - left_seen < 500
```

## C / C++ (ESP32, Arduino)

```c
#include <stdint.h>

/* Сире число з кадру: байти, маска, зсув до нульового біта. */
uint32_t field(const uint8_t *data, int byte, int length, uint32_t mask) {
    uint32_t word = 0;
    for (int i = 0; i < length; i++) word = (word << 8) | data[byte + i];
    word &= mask;
    while (!(mask & 1)) { mask >>= 1; word >>= 1; }
    return word;
}

/* float speed = field(data, 0, 2, 0xFFFF) * 0.01f;    кадр 0x354 */
/* int   door  = field(data, 0, 1, 0x08) == 1;         кадр 0x60D */
```

На ESP32 режим «тільки слухати» це `TWAI_MODE_LISTEN_ONLY`.

## Готовий DBC (бібліотека cantools)

```python
import cantools
db = cantools.database.load_file("megane2-can.dbc")
print(db.decode_message(0x354, bytes.fromhex("13 88 00 00 00 00 00 00")))
```

DBC не вміє позначити «немає даних» для числових полів: відкидайте такі значення самі, вони вказані в таблиці сигналів.
