"""Перевіряє таблицю: py tools/check.py   (Python 3.9+, без бібліотек)"""
import re
import sys

from table import STATUS, bits_of, read, signal


def check(frames, signals):
    errors, known = [], {}
    for n, f in enumerate(frames, 2):
        where = f"frames.csv:{n} {f['id']}"
        if not re.fullmatch(r"0x[0-7][0-9A-F]{2}", f["id"]):
            errors.append(f"{where}: ID пишіть як 0x60D")
            continue
        if f["id"] in known:
            errors.append(f"{where}: такий кадр уже є")
        if not (f["length"].isdigit() and 1 <= int(f["length"]) <= 8):
            errors.append(f"{where}: довжина кадру має бути 1…8")
            continue
        known[f["id"]] = f

    names, used = {}, {}
    for n, row in enumerate(signals, 2):
        where = f"signals.csv:{n} {row['id']} {row['name']}"
        frame = known.get(row["id"])
        if not frame:
            errors.append(f"{where}: такого кадру немає у frames.csv, додайте його туди")
            continue
        if frame["decoded"] != "yes":
            errors.append(f"{where}: кадри іммобілайзера й замка керма не розшифровуємо")
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]{0,31}", row["name"]):
            errors.append(f"{where}: назва лише латинськими літерами й цифрами, до 32 знаків")
        if row["name"].lower() in names:
            errors.append(f"{where}: така назва вже є в рядку {names[row['name'].lower()]}")
        names[row["name"].lower()] = n
        if row["status"] not in STATUS:
            errors.append(f"{where}: невідомий статус «{row['status']}», можна: {', '.join(STATUS)}")
        if not row["what"]:
            errors.append(f"{where}: порожнє поле what")
        if row["status"] == "reported" and not (row["car"] and (row["example"] or row["proof"])):
            errors.append(f"{where}: для reported потрібні car і доказ (example або proof)")
        try:
            sig = signal(row)
        except (ValueError, TypeError) as e:
            errors.append(f"{where}: не читається число: {e}")
            continue
        top = (1 << sig["width"]) - 1
        if not sig["mask"] or sig["mask"] >> sig["shift"] != top:
            errors.append(f"{where}: біти маски мають іти підряд")
            continue
        if sig["length"] < 1 or sig["mask"] >> (8 * sig["length"]):
            errors.append(f"{where}: маска більша за length байтів")
            continue
        size = int(frame["length"])
        if sig["byte"] < 0 or sig["byte"] + sig["length"] > size:
            errors.append(f"{where}: поле виходить за межі кадру ({size} байтів)")
            continue
        if sig["factor"] == 0:
            errors.append(f"{where}: factor не може бути 0")
        if any(not 0 <= v <= top for v in [*sig["values"], sig["no_value"] or 0]):
            errors.append(f"{where}: values або no_value не вміщуються в маску")
        if sig["example"] and len(sig["example"]) != size:
            errors.append(f"{where}: example має бути цілим кадром, {size} байтів")
        for bit in sorted(bits_of(sig)):
            other = used.setdefault((row["id"], bit), row["name"])
            if other != row["name"]:
                errors.append(f"{where}: біт {bit % 8} байта {bit // 8} уже зайнятий сигналом {other}")
                break
    return errors


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    frames, signals = read("frames.csv"), read("signals.csv")
    errors = check(frames, signals)
    print("\n".join(errors) if errors else f"Гаразд: {len(frames)} кадрів, {len(signals)} сигналів")
    sys.exit(bool(errors))
