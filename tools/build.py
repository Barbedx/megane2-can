"""Збирає Excel, DBC, Markdown і скіл з data/.   py tools/build.py

  --without-matrix   без рядків, що спираються лише на матрицю Renault
  --out ТЕКА         куди писати (типово корінь репозиторію)
"""
import argparse
import datetime
import io
import re
import sys
import zipfile
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from check import check
from table import ROOT, STATUS, raw_of, read, signal

SKILL = "renault-megane-2-can"
TEMPLATES = ROOT / "tools" / "templates"
WARNING = (
    "**Лише для читання шини.** Готових команд тут немає навмисно. Це основна шина машини: на ній мотор, ABS/ESP, "
    "підсилювач керма й подушки. Чужий кадр може вимкнути світло, заглушити мотор або викликати помилки на ходу. "
    "Ставте CAN-контролер у режим «тільки слухати» (listen-only)."
)
QUICK = """VehicleSpeed EngineSpeed CoolantTemp OutsideTemp FuelLevel Odometer BatteryVoltage DoorFLOpen DoorFROpen DoorRLOpen
DoorRROpen TrunkOpen IndicatorLeft IndicatorRight DippedBeamOn MainBeamOn Handbrake BrakePedal ReverseGear SteeringAngle
IgnitionOn MilRequest""".split()
UNIT_EN = {"°": "deg", "°/с": "deg/s", "°C": "degC", "об/хв": "rpm", "км/год": "km/h", "м/с²": "m/s2", "м": "m", "км": "km",
           "Вт": "W", "А": "A", "В": "V", "лк": "lux", "мм³": "mm3", "л": "l"}
DAY = (2026, 1, 1, 0, 0, 0)  # сталий час у архівах, щоб збірка не змінювалась без змін у даних


def num(x):
    return ("%.10g" % x).replace("-", "−")


def place(s):
    first, last = s["byte"], s["byte"] + s["length"] - 1
    return f"data[{first}]" if first == last else f"data[{first}..{last}]"


def bits(s):
    a, b = s["shift"], s["shift"] + s["width"] - 1
    return str(a) if a == b else f"{b}…{a}"


def mask(s):
    return f"0x{s['mask']:0{2 * s['length']}X}"


def formula(s):
    if s["factor"] == 1 and not s["offset"]:
        return "raw"
    out = "raw" if s["factor"] == 1 else f"raw × {num(s['factor'])}"
    if s["offset"]:
        out += f" {'+' if s['offset'] > 0 else '−'} {num(abs(s['offset']))}"
    return out


def values(s):
    return "; ".join(f"{k} = {uk}" for k, (_, uk) in s["values"].items())


def result(s):
    """Що дає приклад: 'raw 5 -> 50 км/год'."""
    if not s["example"]:
        return ""
    raw = raw_of(s, s["example"])
    if s["values"]:
        text = s["values"][raw][1] if raw in s["values"] else str(raw)
        return f"{raw} = {text}" if raw in s["values"] else text
    if formula(s) == "raw" and not s["unit"]:
        return str(raw)
    v = round(raw * s["factor"] + s["offset"], 4)
    return f"{raw} → {num(v)} {s['unit']}".strip()


def limits(s):
    out = values(s)
    if s["no_value"] is not None:
        out += ("; " if out else "") + f"{s['no_value']} (0x{s['no_value']:X}) = немає даних"
    return out


def status(s):
    return STATUS[s["status"]][0]


def table(head, rows):
    cell = lambda x: str(x).replace("|", "\\|")
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head), *("| " + " | ".join(map(cell, r)) + " |" for r in rows)])


def md_quick(sigs):
    by = {s["name"]: s for s in sigs}
    rows = [(s["what"], f"`{s['id']}`", f"`{place(s)}`", f"`{mask(s)}`", " ".join(filter(None, [formula(s), s["unit"]])) if not s["values"] else values(s), status(s))
            for s in (by[n] for n in QUICK if n in by)]
    return table(["Що", "ID", "Байт", "Маска", "Формула або значення", "Статус"], rows)


def md_signals(frames, sigs):
    out = ["# Кадри й сигнали", "", "Приклади взяті зі справжніх записів, пробіг у них вигаданий.", "", "## Зміст", ""]
    out += [table(["ID", "Хто шле", "Період, мс", "Байтів", "Про що"],
                  [(f"`{f['id']}`", f["sender"], f["period_ms"] or "?", f["length"], f["about"] + ("" if f["decoded"] == "yes" else " (не розшифровано навмисно, не чіпати)")) for f in frames]), ""]
    out += ["Період виміряний на машині. Коли шина засинає, кадри зникають.", ""]
    for f in frames:
        mine = [s for s in sigs if s["id"] == f["id"]]
        if not mine:
            continue
        out += [f"## {f['id']} {f['name']}: {f['about']}", "", f"Шле: {f['sender']}. Період: {f['period_ms'] + ' мс' if f['period_ms'] else 'невідомий'}. Довжина: {f['length']}.", ""]
        out += [table(["Сигнал", "Що це", "Байт", "Маска", "Формула", "Од.", "Значення", "Статус"],
                      [(f"`{s['name']}`", s["what"], f"`{place(s)}`", f"`{mask(s)}`", formula(s), s["unit"], limits(s), status(s)) for s in mine]), ""]
        for s in mine:
            bit = [f"приклад `{s['example'].hex(' ').upper()}` → {result(s)}" if s["example"] else "", s["evidence"], s["note"],
                   f"надіслав(ла) {s['found_by']}, машина: {s['car']}" if s["status"] == "reported" else ""]
            out.append(f"- `{s['name']}`: " + ". ".join(x[0].upper() + x[1:].rstrip(".") for x in bit if x) + ".")
        out.append("")
    return "\n".join(out)


def dbc(frames, sigs):
    clean = lambda t: t.encode("ascii", "replace").decode().replace('"', "'")
    nodes = sorted({f["node"] for f in frames})
    out = ['VERSION ""', "", "NS_ :", "", "BS_:", "", "BU_: " + " ".join(nodes), ""]
    tail = [f'CM_ "Renault Megane II, main CAN bus, 500 kbit/s. READ ONLY: do not transmit on this bus. Source: https://github.com/Barbedx/megane2-can, CC BY 4.0.";']
    for f in frames:
        mine = [s for s in sigs if s["id"] == f["id"]]
        cid = int(f["id"], 16)
        out.append(f"BO_ {cid} {f['name']}: {f['length']} {f['node']}")
        for s in mine:
            msb = s["shift"] + s["width"] - 1
            start = (s["byte"] + s["length"] - 1 - msb // 8) * 8 + msb % 8
            f_, o_ = s["factor"], s["offset"]
            top = ((1 << s["width"]) - 1) * f_ + o_
            unit = UNIT_EN.get(s["unit"], clean(s["unit"]))
            out.append(f' SG_ {s["name"]} : {start}|{s["width"]}@0+ ({f_:.10g},{o_:.10g}) [{o_:.10g}|{top:.10g}] "{unit}" Vector__XXX')
            note = f" Raw {s['no_value']} = no value." if s["no_value"] is not None else ""
            tail.append(f'CM_ SG_ {cid} {s["name"]} "Status: {STATUS[s["status"]][1]}.{note}";')
            if s["values"]:
                tail.append(f"VAL_ {cid} {s['name']} " + " ".join(f'{k} "{clean(en)}"' for k, (en, _) in sorted(s["values"].items())) + " ;")
        out.append("")
    return "\n".join(out + tail) + "\n"


def stored_zip(files):
    """Архів без стиснення і зі сталим часом: однакові дані дають однаковий файл."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
        for name, data in files:
            info = zipfile.ZipInfo(name, DAY)
            info.create_system = 3
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    return buf.getvalue()


def xlsx(frames, sigs, nuances):
    wb = Workbook()
    head_fill = PatternFill("solid", fgColor="1F3A4D")
    fills = {"verified": "DDEFE0", "matrix": "FFF3CC", "assumption": "F8DDD5", "reported": "DCE6F5"}

    def sheet(title, head, rows, widths, colour=None):
        ws = wb.create_sheet(title)
        ws.append(head)
        for r in rows:
            ws.append(r)
        for c in ws[1]:
            c.font, c.fill = Font(bold=True, color="FFFFFF"), head_fill
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        for row in ws.iter_rows():
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes, ws.auto_filter.ref = ("C2" if colour else "A2"), ws.dimensions
        if colour:
            for r, s in enumerate(sigs, 2):
                ws.cell(r, colour).fill = PatternFill("solid", fgColor=fills[s["status"]])
        return ws

    ws = wb.active
    ws.title = "Як читати"
    ws.column_dimensions["A"].width = 120
    text = ["CAN Megane II: довідник на читання", WARNING, *(TEMPLATES / "reading.md").read_text(encoding="utf-8").splitlines()]
    for line in filter(None, (re.sub(r"[*`]|^## ", "", t) for t in text)):
        ws.append([line])
        ws.cell(ws.max_row, 1).alignment = Alignment(wrap_text=True, vertical="top")
    ws["A1"].font, ws["A2"].font = Font(bold=True, size=16), Font(bold=True, color="A02020")

    about = {f["id"]: f for f in frames}
    sheet("Сигнали", ["ID", "Сигнал", "Що це", "Хто шле", "Період, мс", "Байт", "Біти", "Маска", "Формула", "Одиниці", "Значення",
                      "Приклад: сирий кадр", "Приклад: результат", "Статус", "Чим підтверджено", "Примітка", "Хто знайшов", "Машина"],
          [[s["id"], s["name"], s["what"], about[s["id"]]["sender"], int(about[s["id"]]["period_ms"]) if about[s["id"]]["period_ms"] else "?", place(s), bits(s), mask(s),
            formula(s), s["unit"], limits(s), s["example"].hex(" ").upper(), result(s), status(s), s["evidence"], s["note"], s["found_by"], s["car"]] for s in sigs],
          [8, 25, 34, 20, 9, 12, 8, 11, 20, 9, 42, 25, 24, 22, 44, 50, 13, 24], 14)
    sheet("Кадри", ["ID", "Назва", "Хто шле", "Період, мс", "Байтів", "Про що", "Розшифровано"],
          [[f["id"], f["name"], f["sender"], int(f["period_ms"]) if f["period_ms"] else "?", int(f["length"]), f["about"],
            "так" if f["decoded"] == "yes" else "навмисно ні, не чіпати"] for f in frames], [8, 20, 26, 12, 9, 70, 24])
    rows, section = [], ""
    for line in nuances.splitlines():
        if line.startswith("## "):
            section = line[3:]
        elif m := re.match(r"- \*\*(.+?)\.\*\* (.+)", line):
            rows.append([section, m[1], m[2].replace("`", "")])
    sheet("Нюанси", ["Розділ", "Що", "Пояснення"], rows, [26, 34, 110])
    wb.properties.creator = "megane2-can"
    wb.properties.created = datetime.datetime(*DAY)
    buf = io.BytesIO()
    wb.save(buf)
    with zipfile.ZipFile(buf) as z:
        parts = [(n, z.read(n)) for n in z.namelist()]
    parts = [(n, re.sub(rb"(<dcterms:modified[^>]*>)[^<]*", rb"\g<1>2026-01-01T00:00:00Z", d) if n == "docProps/core.xml" else d) for n, d in parts]
    return stored_zip(parts)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--without-matrix", action="store_true")
    ap.add_argument("--out", type=Path, default=ROOT)
    a = ap.parse_args()
    frames, rows = read("frames.csv"), read("signals.csv")
    if errors := check(frames, rows):
        sys.exit("\n".join(errors))
    if a.without_matrix:
        rows = [r for r in rows if r["status"] != "matrix"]
        frames = [f for f in frames if f["decoded"] != "yes" or any(r["id"] == f["id"] for r in rows)]
    order = {f["id"]: i for i, f in enumerate(frames)}
    sigs = sorted(map(signal, rows), key=lambda s: order[s["id"]])

    tpl = lambda n: (TEMPLATES / n).read_text(encoding="utf-8")
    nuances = (ROOT / "data" / "nuances.md").read_text(encoding="utf-8")
    reading, code = tpl("reading.md").strip(), tpl("code.md")
    counts = f"кадрів: {len(frames)}, сигналів: {len(sigs)}, з них перевірено на машині: {sum(s['status'] == 'verified' for s in sigs)}"
    signals, quick, db, xl = md_signals(frames, sigs), md_quick(sigs), dbc(frames, sigs), xlsx(frames, sigs, nuances)
    skill = tpl("SKILL.md")
    for key, text in (("WARNING", WARNING), ("COUNTS", counts), ("READING", reading), ("QUICK", quick)):
        skill = skill.replace("{{" + key + "}}", text)

    down = lambda t: re.sub(r"^(#+ )", r"#\1", t, flags=re.M)  # заголовки на рівень нижче
    parts = re.split(r"(```.*?```)", code, flags=re.S)          # у коді # це коментар, не заголовок
    code_down = "".join(p if p.startswith("```") else down(p) for p in parts)
    single = "\n\n".join([
        "# CAN Megane II: довідник на читання", WARNING,
        f"Тут {counts}. Файл самодостатній: його можна дати будь-якому ШІ. Чого тут немає, того довідник не знає: не вгадуйте ID і не беріть їх з інших моделей.",
        reading, "## Найчастіше питають", quick, down(signals).strip(), down(nuances).strip(), code_down.strip()]) + "\n"

    files = {"SKILL.md": skill, "references/signals.md": signals, "references/nuances.md": nuances, "references/code.md": code,
             "assets/megane2-can.dbc": db, "assets/megane2-can.xlsx": xl}
    files = {n: d if isinstance(d, bytes) else d.encode("utf-8") for n, d in files.items()}
    out = {f"skill/{SKILL}/{n}": d for n, d in files.items()}
    out |= {"download/megane2-can.xlsx": xl, "download/megane2-can.dbc": files["assets/megane2-can.dbc"], "download/megane2-can.md": single.encode("utf-8"),
            f"download/{SKILL}.zip": stored_zip([(f"{SKILL}/{n}", d) for n, d in files.items()])}
    for name, data in out.items():
        p = a.out / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
    print("Зібрано:", counts)


if __name__ == "__main__":
    main()
