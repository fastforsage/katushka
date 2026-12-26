#!/usr/bin/env python3
"""Генератор схемы шила Nagra (Mega 2560 shield).

Схема намеренно «плоская»: вся связность через нет-метки (labels), без проводов.
Это упрощает автогенерацию; нет-таблица в docs/nagra-shield-nets.md — источник правды.

Запуск:  python3 gen_schematic.py   (перезаписывает nagra-shield.kicad_sch, .kicad_sym, sym-lib-table)
"""
import uuid
import os

HERE = os.path.dirname(os.path.abspath(__file__))
PITCH = 2.54  # KiCad grid unit = 50 mil
LIB_PREFIX = "nagra-shield"  # префикс библиотеки; lib_id экземпляров = "nagra-shield:SYMBOL"

# Детерминированные UUID: uuid5 от счётчика — перегенерация даёт побайтово
# одинаковый файл (иначе git видит шум при каждом запуске).
_UID_NS = uuid.UUID("ca1a6b52-9f3e-4c1a-9c8b-000000000001")  # фиксированный неймспейс
_uid_counter = 0


def uid():
    global _uid_counter
    _uid_counter += 1
    return str(uuid.uuid5(_UID_NS, f"nagra-shield-{_uid_counter}"))


# ---------------------------------------------------------------------------
# Символы
# ---------------------------------------------------------------------------
def snap(v):
    """Притянуть координату к сетке KiCad 50 mil = 1.27 мм."""
    return round(v / 1.27) * 1.27


def make_symbol(name, left_pins, right_pins=(), box_w=24.0, prefix=LIB_PREFIX, nc=()):
    """Символ: левый столбец выводов слева, правый — справа; пины 1..N последовательно.

    Имена пинов внутри символа делаются уникальными (суффикс _2, _3 при дублях);
    номера выводов сквозные 1..N (без дублей между столбцами!).

    ВАЖНО: имя блока в lib_symbols схемы должно совпадать с lib_id экземпляров,
    т.е. иметь префикс библиотеки ("nagra-shield:") — иначе KiCad не сматчит
    символ и все метки станут висячими. В файле библиотеки .kicad_sym имена
    даются без префикса (префикс добавляет sym-lib-table).

    KiCad при инстанцировании переворачивает ось Y символа: пины с relative_y=k
    ложатся на лист в instance_y - k. Поэтому столбцы строим с y<=0 (pin 1 сверху),
    а позиции меток в main() считаем как y - py.

    nc — имена выводов, которым ставим тип no_connect (неиспользуемые: ERC не
    ругается на них как на неподключённые).
    """
    lib_name = f"{prefix}:{name}" if prefix else name
    ncset = set(nc)
    box_w = round(box_w / 2.54) * 2.54  # полуширина кратно 1.27 -> пины на сетке

    def column(names, x):
        out = []
        y = 0.0
        seen = {}
        for nm in names:
            seen[nm] = seen.get(nm, 0) + 1
            uname = nm if seen[nm] == 1 else f"{nm}_{seen[nm]}"
            etype = "no_connect" if nm in ncset else "bidirectional"
            out.append((uname, len(out) + 1, x, y, etype))
            y -= PITCH
        return out

    pins = column(left_pins, -box_w / 2) + column(right_pins, box_w / 2)
    # сквозная нумерация 1..N по всем столбцам
    pins = [(nm, i + 1, x, y, t) for i, (nm, _, x, y, t) in enumerate(pins)]
    ys = [p[3] for p in pins]
    top = min(ys) - 3
    bot = max(ys) + 3
    lines = []
    lines.append(f'\t(symbol "{lib_name}"')
    lines.append('\t\t(pin_names (offset 1.016))')
    lines.append('\t\t(in_bom yes) (on_board yes)')
    lines.append(f'\t\t(property "Reference" "U?" (at 0 {top - 2} 0)')
    lines.append('\t\t\t(effects (font (size 1.27 1.27)))\n\t\t)')
    lines.append(f'\t\t(property "Value" "{name}" (at 0 {bot + 2} 0)')
    lines.append('\t\t\t(effects (font (size 1.27 1.27)))\n\t\t)')
    for prop in ("Footprint", "Datasheet", "ki_keywords", "ki_description"):
        lines.append(f'\t\t(property "{prop}" "" (at 0 0 0)')
        lines.append('\t\t\t(effects (font (size 1.27 1.27)) hide)\n\t\t)')
    lines.append(f'\t\t(symbol "{name}_0_1"')
    lines.append(f'\t\t\t(rectangle (start {-box_w / 2} {top}) (end {box_w / 2} {bot})')
    lines.append('\t\t\t\t(stroke (width 0.254) (type solid)) (fill (type background)))')
    for nm, num, x, y, etype in pins:
        ang = 0 if x < 0 else 180
        lines.append(f'\t\t\t(pin {etype} line (at {x} {y} {ang}) (length 2.54)')
        lines.append(f'\t\t\t\t(name "{nm}" (effects (font (size 1.0 1.0))))')
        lines.append(f'\t\t\t\t(number "{num}" (effects (font (size 1.0 1.0))))')
        lines.append('\t\t\t)')
    lines.append('\t\t)')
    lines.append('\t)')
    return "\n".join(lines), pins


# ---------------------------------------------------------------------------
# Описание схемы
# ---------------------------------------------------------------------------
SYMBOLS = {}      # name -> pins[(name, num, x, y)]
PLACEMENTS = []   # (ref, symbol, x, y)
LABELS = {}       # net -> [(ref, pinname)]
BARE_BLOCKS = []  # блоки символов с голыми именами — для файла библиотеки .kicad_sym


def add_sym(name, left, right=(), w=24.0, nc=()):
    sexpr, pins = make_symbol(name, left, right, w, prefix=LIB_PREFIX, nc=nc)
    bare, _ = make_symbol(name, left, right, w, prefix="", nc=nc)
    SYMBOLS[name] = pins
    BARE_BLOCKS.append(bare)
    return sexpr


def place(ref, sym, x, y):
    PLACEMENTS.append((ref, sym, snap(x), snap(y)))


def net(name, *members):
    LABELS.setdefault(name, []).extend(members)


def main():
    lib_blocks = []

    mega_left = ["IOREF", "RST", "3V3", "+5V", "GND", "GND", "VIN"] + \
        [f"D{i}" for i in range(22)]
    mega_right = [f"A{i}" for i in range(16)] + [f"D{i}" for i in range(22, 54)]
    # неиспользуемые выводы Mega помечаем no_connect, чтобы ERC не ругался
    mega_used = {"+5V", "GND", "A0", "A1"} | \
        {f"D{i}" for i in (4, 5, 6, 7, 8, 9, 10, 12, 40, 43)} | \
        {f"D{i}" for i in range(22, 28)} | {f"D{i}" for i in range(30, 38)}
    mega_nc = [nm for nm in mega_left + mega_right if nm not in mega_used]
    lib_blocks.append(add_sym("MEGA2560R3", mega_left, mega_right, w=60.0, nc=mega_nc))

    # Порядок выводов = физический MKS TMC2209 V2.0 (официальная SIZE_PIN.png):
    # слева сверху вниз DIR, STEP, CLK, PDN/UART, UART, MS2, MS1, EN.
    # CLK/PDN_UART/UART не задействованы (standalone-режим MS1/MS2->5V) -> no_connect
    lib_blocks.append(add_sym("CONN_TMC2209",
                              ["DIR", "STEP", "CLK", "PDN_UART", "UART", "MS2", "MS1", "EN"],
                              ["GND", "VDD", "1B", "1A", "2A", "2B", "GND", "VM"],
                              w=30.0, nc=("CLK", "PDN_UART", "UART")))
    # LCD 2004A: порядок выводов = физический HD44780 (16 пинов, гребёнка в ряд)
    lib_blocks.append(add_sym("CONN_LCD2004",
                              ["VSS", "VDD", "VEE", "RS", "RW", "E"] +
                              [f"D{i}" for i in range(8)] + ["BLA", "BLK"],
                              (), w=24.0, nc=("D0", "D1", "D2", "D3")))
    lib_blocks.append(add_sym("CONN_KEYPAD",
                              ["ROW0", "ROW1", "ROW2", "ROW3", "COL0", "COL1", "COL2", "COL3"],
                              (), w=24.0))
    lib_blocks.append(add_sym("CONN_JOY", ["VRX", "VRY", "SW", "VCC", "GND"], (), w=20.0))
    lib_blocks.append(add_sym("CONN_SENSOR", ["OUT", "VCC", "GND"], (), w=20.0))
    lib_blocks.append(add_sym("CONN_BUZZ", ["IO", "GND"], (), w=16.0))
    lib_blocks.append(add_sym("CONN_RGB", ["R", "G", "B", "COM"], (), w=16.0))
    lib_blocks.append(add_sym("CONN_SERVO", ["SIG", "VCC", "GND"], (), w=16.0))
    lib_blocks.append(add_sym("CONN_MOTOR", ["A1", "A2", "B1", "B2"], (), w=16.0))
    lib_blocks.append(add_sym("CONN_PWRIN", ["VINP", "VINM"], (), w=16.0))
    lib_blocks.append(add_sym("CONN_MP1584", ["VINP", "VINM", "VOUTP", "VOUTM"], (), w=20.0))
    lib_blocks.append(add_sym("CONN_POT", ["HI", "WIP", "LO"], (), w=16.0))
    lib_blocks.append(add_sym("CONN_JMP2", ["A", "B"], (), w=12.0))
    lib_blocks.append(add_sym("CONN_JMP3", ["1", "2", "3"], (), w=12.0))
    lib_blocks.append(add_sym("DIODE_SS54", ["A", "K"], (), w=12.0))
    lib_blocks.append(add_sym("RES", ["1", "2"], (), w=12.0))
    lib_blocks.append(add_sym("CAP", ["1", "2"], (), w=12.0))
    lib_blocks.append(add_sym("CAP_POL", ["1", "2"], (), w=12.0))
    lib_blocks.append(add_sym("FUSE", ["1", "2"], (), w=12.0))

    # --- расстановка ----------------------------------------------------------
    place("U1", "MEGA2560R3", 105, 105)
    place("J4", "CONN_TMC2209", 185, 45)
    place("J6", "CONN_LCD2004", 185, 70)
    place("J7", "CONN_KEYPAD", 185, 118)
    place("J8", "CONN_JOY", 185, 143)
    place("J9", "CONN_SENSOR", 185, 158)
    place("J10", "CONN_BUZZ", 185, 170)
    place("J11", "CONN_RGB", 185, 180)
    place("J12", "CONN_SERVO", 185, 192)
    place("J1", "CONN_PWRIN", 250, 30)
    place("F1", "FUSE", 250, 45)
    place("D1", "DIODE_SS54", 250, 57)
    place("C1", "CAP_POL", 250, 70)
    place("C2", "CAP", 250, 82)
    place("J2", "CONN_MP1584", 250, 97)
    place("JP1", "CONN_JMP2", 250, 122)
    place("JP2", "CONN_JMP3", 250, 135)
    place("JP3", "CONN_JMP3", 250, 147)
    place("C3", "CAP_POL", 250, 160)
    place("C4", "CAP", 250, 172)
    place("J5", "CONN_MOTOR", 250, 185)
    place("J13", "CONN_POT", 250, 197)
    place("R1", "RES", 220, 85)

    # --- нет-таблица ----------------------------------------------------------
    # цепь защиты входа: клеммы -> предохранитель -> диод (последовательно!) -> шина 12В
    net("12V_IN", ("J1", "VINP"), ("F1", "1"))
    net("12V_F", ("F1", "2"), ("D1", "A"))
    net("12V", ("D1", "K"), ("J2", "VINP"),
        ("C1", "1"), ("C2", "1"), ("J4", "VM"), ("C3", "1"), ("J11", "COM"))
    net("GND", ("J1", "VINM"), ("C1", "2"), ("C2", "2"), ("J2", "VINM"), ("J2", "VOUTM"),
        ("J4", "GND"), ("J4", "GND_2"), ("J6", "VSS"), ("J6", "BLK"), ("J6", "RW"),
        ("J8", "GND"), ("J9", "GND"), ("J10", "GND"), ("J12", "GND"),
        ("J13", "LO"), ("U1", "GND"), ("U1", "GND_2"),
        ("C3", "2"), ("C4", "2"), ("JP2", "3"), ("JP3", "3"))
    net("5V", ("JP1", "B"), ("J6", "VDD"), ("R1", "1"), ("J12", "VCC"),
        ("J8", "VCC"), ("J9", "VCC"), ("J4", "VDD"), ("JP2", "1"), ("JP3", "1"),
        ("U1", "+5V"), ("C4", "1"), ("J13", "HI"))
    net("5V_MP", ("J2", "VOUTP"), ("JP1", "A"))
    # LCD
    net("D22", ("U1", "D22"), ("J6", "RS"))
    net("D23", ("U1", "D23"), ("J6", "E"))
    net("D24", ("U1", "D24"), ("J6", "D4"))
    net("D25", ("U1", "D25"), ("J6", "D5"))
    net("D26", ("U1", "D26"), ("J6", "D6"))
    net("D27", ("U1", "D27"), ("J6", "D7"))
    net("V0", ("J6", "VEE"), ("J13", "WIP"))
    net("BLA", ("J6", "BLA"), ("R1", "2"))
    # клавиатура
    for i in range(4):
        net(f"D{30 + i}", ("U1", f"D{30 + i}"), ("J7", f"ROW{i}"))
        net(f"D{34 + i}", ("U1", f"D{34 + i}"), ("J7", f"COL{i}"))
    # джойстик / датчик / зуммер / RGB / серва
    net("A0", ("U1", "A0"), ("J8", "VRX"))
    net("A1", ("U1", "A1"), ("J8", "VRY"))
    net("D43", ("U1", "D43"), ("J8", "SW"))
    net("D40", ("U1", "D40"), ("J9", "OUT"))
    net("D7", ("U1", "D7"), ("J10", "IO"))
    net("D4", ("U1", "D4"), ("J11", "R"))
    net("D5", ("U1", "D5"), ("J11", "G"))
    net("D6", ("U1", "D6"), ("J11", "B"))
    net("D12", ("U1", "D12"), ("J12", "SIG"))
    # TMC2209 управление
    net("D8", ("U1", "D8"), ("J4", "STEP"))
    net("D9", ("U1", "D9"), ("J4", "DIR"))
    net("D10", ("U1", "D10"), ("J4", "EN"))
    net("MS1", ("J4", "MS1"), ("JP2", "2"))
    net("MS2", ("J4", "MS2"), ("JP3", "2"))
    # CLK/PDN_UART/UART TMC2209, IOREF/RST/3V3/VIN Mega — не задействованы (тип no_connect)
    # мотор: обмотки MKS 1A/1B и 2A/2B на клеммы J5 A1/A2 и B1/B2
    net("MOT_A1", ("J4", "1A"), ("J5", "A1"))
    net("MOT_A2", ("J4", "1B"), ("J5", "A2"))
    net("MOT_B1", ("J4", "2A"), ("J5", "B1"))
    net("MOT_B2", ("J4", "2B"), ("J5", "B2"))

    # --- сборка файла ------------------------------------------------------------
    # KiCad переворачивает Y символа при инстанцировании: пины с relative_y=k
    # ложатся в instance_y - k. Метку ставим туда же -> y - py.
    pin_pos = {}  # (ref, pinname) -> (x, y, rot)
    for ref, sym, x, y in PLACEMENTS:
        for nm, num, px, py, etype in SYMBOLS[sym]:
            pin_pos[(ref, nm)] = (x + px, y - py, 180 if px < 0 else 0)

    sch = []
    sch.append('\t(kicad_sch')
    sch.append('\t\t(version 20230121)')
    sch.append('\t\t(generator "eeschema")')
    sch.append('\t\t(generator_version "8.0")')
    sch.append(f'\t\t(uuid "{uid()}")')
    sch.append('\t\t(paper "A4")')
    sch.append('\t\t(title_block')
    sch.append('\t\t\t(title "Nagra — шил драйверов и интерфейсов для Arduino Mega 2560 R3")')
    sch.append('\t\t\t(date "2026-12-26")')
    sch.append('\t\t\t(rev "A1")')
    sch.append('\t\t)')
    sch.append('\t\t(lib_symbols')
    for b in lib_blocks:
        sch.append(b)
    sch.append('\t\t)')
    for ref, sym, x, y in PLACEMENTS:
        sch.append('\t\t(symbol')
        sch.append(f'\t\t\t(lib_id "nagra-shield:{sym}")')
        sch.append(f'\t\t\t(at {x} {y} 0)')
        sch.append(f'\t\t\t(uuid "{uid()}")')
        sch.append('\t\t\t(unit 1)')
        sch.append(f'\t\t\t(property "Reference" "{ref}" (at {x} {y - 4} 0)')
        sch.append('\t\t\t\t(effects (font (size 1.27 1.27)))\n\t\t\t)')
        sch.append(f'\t\t\t(property "Value" "{sym}" (at {x} {y + 4} 0)')
        sch.append('\t\t\t\t(effects (font (size 1.27 1.27)))\n\t\t\t)')
        sch.append('\t\t)')
    for name, members in LABELS.items():
        for ref, pname in members:
            x, y, rot = pin_pos[(ref, pname)]
            justify = "left" if rot == 0 else "right"
            sch.append(f'\t\t(label "{name}" (at {x} {y} {rot})')
            sch.append(f'\t\t\t(effects (font (size 1.27 1.27)) (justify {justify}))\n\t\t)')
    notes = [
        (250, 24, "Вход 12 В: предохранитель + SS54 (защита от переполюсовки)"),
        (250, 128, "JP1: замкнут = питание от MP1584; разомкнут+USB = от Mega"),
        (250, 141, "JP2/JP3: перемычка 1-2 = MS=HIGH (1/16), 2-3 = MS=GND"),
        (185, 36, "Гнездо TMC2209 (MKS V2.0): DIR STEP CLK PDN/UART UART MS2 MS1 EN"),
        (105, 58, "Arduino Mega 2560 R3: D0-D21 / D22-D53 / A0-A15"),
    ]
    for x, y, txt in notes:
        sch.append(f'\t\t(text "{txt}" (at {x} {y} 0)')
        sch.append('\t\t\t(effects (font (size 1.27 1.27)))\n\t\t)')
    sch.append('\t)')

    out = os.path.join(HERE, "nagra-shield.kicad_sch")
    with open(out, "w") as f:
        f.write("\n".join(sch) + "\n")

    # ВНИМАНИЕ: в .kicad_sym парсер KiCad НЕ терпит (uuid ...) в шапке — без него!
    lib = ['(kicad_symbol_lib', '\t(version 20230121)', '\t(generator "eeschema")']
    for b in BARE_BLOCKS:
        lib.append(b)
    lib.append('\t)')
    with open(os.path.join(HERE, "nagra-shield.kicad_sym"), "w") as f:
        f.write("\n".join(lib) + "\n")

    tbl = open("/usr/share/kicad/template/sym-lib-table").read().rstrip()
    tbl = tbl.rstrip()
    assert tbl.endswith(")")
    tbl = tbl[:-1].rstrip() + "\n" + \
        '\t(lib (name "nagra-shield")(type "KiCad")(uri "${PROJECTDIR}/nagra-shield.kicad_sym")(options "")(descr "Nagra shield custom symbols"))\n)'
    with open(os.path.join(HERE, "sym-lib-table"), "w") as f:
        f.write(tbl)

    docs = ["# Нет-таблица шила Nagra (автогенерация: pcb/nagra-shield/gen_schematic.py)\n"]
    for name in sorted(LABELS):
        docs.append(f"- **{name}**: " + ", ".join(f"{r}.{p}" for r, p in LABELS[name]))
    with open(os.path.join(HERE, "..", "..", "docs", "nagra-shield-nets.md"), "w") as f:
        f.write("\n".join(docs) + "\n")
    print("OK:", out)


if __name__ == "__main__":
    main()