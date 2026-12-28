"""Читає data/*.csv. Спільне для check.py і build.py."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATUS = {  # код у CSV: (українською, англійською для DBC)
    "verified": ("перевірено на машині", "verified on car"),
    "matrix": ("з матриці, на машині не перевірено", "from matrix, not verified on car"),
    "assumption": ("припущення", "assumption"),
    "reported": ("повідомили, не перевірено", "reported, not verified"),
}


def read(name):
    with open(ROOT / "data" / name, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def parse_values(text):
    """'0=off/вимкнено; 1=on/працює' -> {0: ('off', 'вимкнено'), ...}"""
    out = {}
    for part in filter(None, (p.strip() for p in text.split(";"))):
        raw, label = part.split("=", 1)
        if int(raw) in out:
            raise ValueError(f"значення {raw} двічі")
        en, _, uk = label.partition("/")
        out[int(raw)] = (en.strip(), (uk or en).strip())
    return out


def signal(row):
    """Рядок CSV -> числа. Кидає ValueError, якщо поле не читається."""
    mask = int(row["mask"], 16)
    shift = (mask & -mask).bit_length() - 1 if mask else 0
    return {
        **row,
        "cid": int(row["id"], 16), "byte": int(row["byte"]), "length": int(row["length"]),
        "mask": mask, "shift": shift, "width": (mask >> shift).bit_length(),
        "factor": float(row["factor"]), "offset": float(row["offset"]),
        "values": parse_values(row["values"]),
        "no_value": int(row["no_value"], 0) if row["no_value"] else None,
        "example": bytes.fromhex(row["example"]),
    }


def raw_of(sig, data):
    word = int.from_bytes(data[sig["byte"]:sig["byte"] + sig["length"]], "big")
    return (word & sig["mask"]) >> sig["shift"]


def bits_of(sig):
    """Номери бітів у кадрі: байт*8 + біт (біт 0 = молодший)."""
    last = sig["byte"] + sig["length"] - 1
    return {(last - b // 8) * 8 + b % 8 for b in range(sig["shift"], sig["shift"] + sig["width"])}
