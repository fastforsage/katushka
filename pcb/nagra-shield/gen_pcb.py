#!/usr/bin/env python3
"""Генератор layout платы шила Nagra (nagra-shield.kicad_pcb).

Связность берётся из той же нет-таблицы, что и схему: gen_schematic.LABELS.
Гнезда Mega повторяют ФИЗИЧЕСкую сегментацию гребёнок Mega 2560 R3 (проверено
по двум независимым футпринтам: romulofer/kicad_libraries_romulo и
Ardumachine/Arduino_Shields_lib_for_KiCAD — координаты пятаков совпадают):
  верхний ряд  y=10:   [IORF..VIN] 7 поз, разрыв, [A0..A7] 8, разрыв, [A8..A15] 8
  нижний ряд   y=58.26: [SCL..D0] 18 поз, разрыв, [D14..D21] 8, разрыв, [5V 5V] 2
  правый блок  x=93.98/96.52: два столбца по 17 поз (GND + D52..D22 / D53..D23),
                шаг 2.54 вдоль Y; GND-строку не сокетим (GND и так везде).
TMC2209 (MKS V2.0, StepStick 15.24x20.32): два раздельных гнезда 1x08 на расстоянии 15.24.

Запуск:  python3 gen_pcb.py        (перезаписывает nagra-shield.kicad_pcb)
Проверка: kicad-cli pcb drc -D PROJECTDIR=$PWD nagra-shield.kicad_pcb
"""
import os
import sys

# Без этой переменной headless-python не видит стандартных библиотек футпринтов
os.environ.setdefault("KICAD9_FOOTPRINT_DIR", "/usr/share/kicad/footprints")
FPDIR = "/usr/share/kicad/footprints"

import pcbnew  # noqa: E402
import gen_schematic as gs  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MM = 1_000_000  # внутренних единиц KiCad в миллиметре
SOCK = "Connector_PinSocket_2.54mm"
TB = "TerminalBlock_RND"

# ---------------------------------------------------------------------------
# PLACES: одна запись = один футпринт.
#   ref   — имя на плате;  sym — ref символа схемы, у которого берем нет пина
#   axis  — 'x': пины 1..N вдоль +X;  'y': вдоль +Y (футпринт поворачивается)
#   pitch — шаг гребёнки (2.54 у гнезд/резисторов, 5.0 у клеммников, 10.16 у DO-41)
#   order — порядок выводов футпринта = имена выводов символа sym; None = этот
#           пятак не соединяем (осознанно: неиспользуемые выводы, напр. D0..D3 LCD)
# ---------------------------------------------------------------------------
PLACES = [
    # --- интерфейс Mega 2560 R3: сегменты повторяют физические разрывы -------
    ("U1a", SOCK, "PinSocket_1x08_P2.54mm_Vertical", "U1", "x", 2.54, (30.48, 10),
     [None, None, None, "+5V", "GND", "GND_2", None, None]),
    ("U1b", SOCK, "PinSocket_1x08_P2.54mm_Vertical", "U1", "x", 2.54, (50.8, 10),
     ["A0", "A1", None, None, None, None, None, None]),
    ("U1c", SOCK, "PinSocket_1x08_P2.54mm_Vertical", "U1", "x", 2.54, (73.66, 10),
     [None] * 8),
    ("U2a", SOCK, "PinSocket_1x16_P2.54mm_Vertical", "U1", "x", 2.54, (18.796, 58.26),
     [None, None, None, "GND", None, "D12", None, "D10", "D9", "D8",
      "D7", "D6", "D5", "D4", None, None]),
    ("U2b", SOCK, "PinSocket_1x08_P2.54mm_Vertical", "U1", "x", 2.54, (68.58, 58.26),
     [None] * 8),
    ("U2c", SOCK, "PinSocket_1x02_P2.54mm_Vertical", "U1", "x", 2.54, (93.98, 58.26),
     ["+5V", "+5V"]),
    ("U4", SOCK, "PinSocket_1x16_P2.54mm_Vertical", "U1", "y", 2.54, (93.98, 15.08),
     [None, None, None, None, None, None, "D40", None, "D36", "D34", "D32",
      "D30", None, "D26", "D24", "D22"]),
    ("U5", SOCK, "PinSocket_1x16_P2.54mm_Vertical", "U1", "y", 2.54, (96.52, 15.08),
     [None, None, None, None, None, "D43", None, None, "D37", "D35", "D33",
      "D31", None, "D27", "D25", "D23"]),
    # --- TMC2209 MKS V2.0 (StepStick): два столбца 1x08 на расстоянии 15.24 --
    ("J4a", SOCK, "PinSocket_1x08_P2.54mm_Vertical", "J4", "y", 2.54, (112, 8),
     ["DIR", "STEP", None, None, None, "MS2", "MS1", "EN"]),
    ("J4b", SOCK, "PinSocket_1x08_P2.54mm_Vertical", "J4", "y", 2.54, (127.24, 8),
     ["GND", "VDD", "1B", "1A", "2A", "2B", "GND_2", "VM"]),
    # --- периферия: верхняя полоса ------------------------------------------
    # LCD 2004A: пины 7..10 (D0..D3) не соединяем — 4-битный режим, в схеме no_connect
    ("J6", SOCK, "PinSocket_1x16_P2.54mm_Vertical", "J6", "x", 2.54, (12, 4),
     ["VSS", "VDD", "VEE", "RS", "RW", "E", None, None, None, None,
      "D4", "D5", "D6", "D7", "BLA", "BLK"]),
    ("J7", SOCK, "PinSocket_1x08_P2.54mm_Vertical", "J7", "x", 2.54, (60, 4),
     ["ROW0", "ROW1", "ROW2", "ROW3", "COL0", "COL1", "COL2", "COL3"]),
    ("J8", SOCK, "PinSocket_1x05_P2.54mm_Vertical", "J8", "x", 2.54, (86, 4),
     ["VRX", "VRY", "SW", "VCC", "GND"]),
    ("J9", SOCK, "PinSocket_1x03_P2.54mm_Vertical", "J9", "x", 2.54, (104, 4),
     ["OUT", "VCC", "GND"]),
    # --- периферия: правый столбец ------------------------------------------
    ("J5", TB, "TerminalBlock_RND_205-00003_1x04_P5.00mm_Horizontal", "J5",
     "x", 5.0, (110, 40), ["A1", "A2", "B1", "B2"]),
    ("J11", SOCK, "PinSocket_1x04_P2.54mm_Vertical", "J11", "x", 2.54, (110, 52),
     ["R", "G", "B", "COM"]),
    ("J12", SOCK, "PinSocket_1x03_P2.54mm_Vertical", "J12", "x", 2.54, (110, 62),
     ["SIG", "VCC", "GND"]),
    ("J10", SOCK, "PinSocket_1x02_P2.54mm_Vertical", "J10", "x", 2.54, (110, 72),
     ["IO", "GND"]),
    # --- нижняя полоса: питание и сервис -------------------------------------
    # (шаг между компонентами увеличен: у гнёзд/клеммников дворы шире шага пятаков)
    ("J1", TB, "TerminalBlock_RND_205-00001_1x02_P5.00mm_Horizontal", "J1",
     "x", 5.0, (6, 86), ["VINP", "VINM"]),
    ("F1", "Fuse", "Fuseholder_Clip-5x20mm_Bel_FC-203-22_Lateral_P17.80x5.00mm_D1.17mm_Horizontal",
     "F1", "x", 17.8, (20, 86), ["1", "2"]),
    ("D1", "Diode_THT", "D_DO-41_SOD81_P10.16mm_Horizontal", "D1",
     "x", 10.16, (44, 86), ["A", "K"]),
    ("C1", "Capacitor_THT", "CP_Radial_D6.3mm_P2.50mm", "C1", "x", 2.5, (60, 86), ["1", "2"]),
    ("C2", "Capacitor_THT", "C_Disc_D10.0mm_W2.5mm_P5.00mm", "C2", "x", 5.0, (68, 86), ["1", "2"]),
    ("J2", SOCK, "PinSocket_1x04_P2.54mm_Vertical", "J2", "x", 2.54, (80, 86),
     ["VINP", "VINM", "VOUTP", "VOUTM"]),
    ("JP1", SOCK, "PinSocket_1x02_P2.54mm_Vertical", "JP1", "x", 2.54, (94, 86), ["A", "B"]),
    ("JP2", SOCK, "PinSocket_1x03_P2.54mm_Vertical", "JP2", "x", 2.54, (102, 86), ["1", "2", "3"]),
    ("JP3", SOCK, "PinSocket_1x03_P2.54mm_Vertical", "JP3", "x", 2.54, (112, 86), ["1", "2", "3"]),
    ("C3", "Capacitor_THT", "CP_Radial_D6.3mm_P2.50mm", "C3", "x", 2.5, (124, 86), ["1", "2"]),
    ("C4", "Capacitor_THT", "C_Disc_D10.0mm_W2.5mm_P5.00mm", "C4", "x", 5.0, (132, 86), ["1", "2"]),
    ("J13", SOCK, "PinSocket_1x03_P2.54mm_Vertical", "J13", "x", 2.54, (144, 86),
     ["HI", "WIP", "LO"]),
    ("R1", "Resistor_THT", "R_Axial_DIN0207_L6.3mm_D2.5mm_P10.16mm_Horizontal",
     "R1", "x", 10.16, (10, 70), ["1", "2"]),
]

# Отверстия крепления M3 по углам
MOUNTS = [(5, 5), (155, 5), (5, 95), (155, 95)]


def load_fp(lib, fpname):
    """Футпринт из стандартной библиотеки KiCad (headless: по пути к .pretty)."""
    fp = pcbnew.FootprintLoad(os.path.join(FPDIR, lib + ".pretty"), fpname)
    if fp is None:
        raise SystemExit(f"НЕ НАЙДЕН ФУТПРИНТ: {lib}:{fpname}")
    return fp


def numbered_pads(fp):
    """Группы пятаков по номеру (1..N), внутри — отсортированы по (y,x).

    У некоторых футпринтов номера дублируются (например, фьюздержатель: по два
    пятака на вывод для двустороннего монтажа) — возвращаем список групп,
    по одной на вывод гребёнки.
    """
    bynum = {}
    for p in fp.Pads():
        if p.GetNumber() not in ("", None):
            bynum.setdefault(int(p.GetNumber()), []).append(p)
    return [sorted(v, key=lambda p: (p.GetPosition().y, p.GetPosition().x))
            for _, v in sorted(bynum.items())]


def place_strip(ref, fp, groups, axis, pitch, first):
    """Ставим футпринт так, чтобы группы пятаков 1..N легли на гребёнку.

    Подбираем поворот (0/90/180/270), при котором ряд идёт вдоль нужной оси;
    затем смещаем так, чтобы группа 1 села на first. Проверяем все группы.
    """
    reps = [g[0] for g in groups]
    targets = [(first[0] + i * pitch if axis == "x" else first[0],
                first[1] + i * pitch if axis == "y" else first[1])
               for i in range(len(reps))]
    for deg in (0, 90, 180, 270):
        fp.SetOrientation(pcbnew.EDA_ANGLE(deg, pcbnew.DEGREES_T))
        pos = [(p.GetPosition().x / MM, p.GetPosition().y / MM) for p in reps]
        dx = [round(pos[i + 1][0] - pos[i][0], 3) for i in range(len(pos) - 1)]
        dy = [round(pos[i + 1][1] - pos[i][1], 3) for i in range(len(pos) - 1)]
        if axis == "x" and all(abs(d - pitch) < 1e-6 for d in dx) and all(abs(d) < 1e-6 for d in dy):
            break
        if axis == "y" and all(abs(d - pitch) < 1e-6 for d in dy) and all(abs(d) < 1e-6 for d in dx):
            break
    else:
        raise SystemExit(f"{ref}: не удалось выровнять гребёнку вдоль оси {axis}")
    ox = targets[0][0] - pos[0][0]
    oy = targets[0][1] - pos[0][1]
    fp.SetPosition(pcbnew.VECTOR2I(int(round(ox * MM)), int(round(oy * MM))))
    for group, (tx, ty) in zip(groups, targets):
        gx, gy = group[0].GetPosition().x / MM, group[0].GetPosition().y / MM
        if abs(gx - tx) > 1e-6 or abs(gy - ty) > 1e-6:
            raise SystemExit(f"{ref}: группа пятаков не села: "
                             f"({gx},{gy}) != ({tx},{ty})")


def main():
    gs.main()  # перегенерирует схему/библиотеку/нет-таблицу и заполнит gs.LABELS

    # обратная карта (ref, pin) -> имя нета
    rev = {}
    for netname, members in gs.LABELS.items():
        for ref, pin in members:
            rev[(ref, pin)] = netname

    board = pcbnew.BOARD()
    # Правила DRC: зазор 0.2 мм — тот же, под который трассирует Freerouting.
    # Без этой строки BOARD.Save() пишет в .kicad_pro min_clearance=0,
    # и DRC молчит о зазорах на меди (проверено: 431 нарушение при 0.0).
    board.GetDesignSettings().m_MinClearance = 200000
    ni = board.GetNetInfo()
    netcache = {}

    def get_net(name):
        if name not in netcache:
            n = ni.GetNetItem(name)
            if n is None:
                n = pcbnew.NETINFO_ITEM(board, name)
                board.Add(n)
            netcache[name] = n
        return netcache[name]

    # контур платы 160x100
    for (x1, y1), (x2, y2) in [((0, 0), (160, 0)), ((160, 0), (160, 100)),
                                ((160, 100), (0, 100)), ((0, 100), (0, 0))]:
        ln = pcbnew.PCB_SHAPE(board)
        ln.SetShape(pcbnew.SHAPE_T_SEGMENT)
        ln.SetStart(pcbnew.VECTOR2I(x1 * MM, y1 * MM))
        ln.SetEnd(pcbnew.VECTOR2I(x2 * MM, y2 * MM))
        ln.SetLayer(pcbnew.Edge_Cuts)
        board.Add(ln)

    for x, y in MOUNTS:
        fp = load_fp("MountingHole", "MountingHole_3.2mm_M3")
        fp.SetReference(f"H{x}_{y}")
        fp.SetPosition(pcbnew.VECTOR2I(x * MM, y * MM))
        # надпись крепления уводим за контур платы: на плате она не нужна,
        # а внутри перекрывает шелкографию соседних гнёзд
        for f in fp.GetFields():
            if f.GetName() == "Reference":
                fy = -4 if y < 50 else 104
                f.SetTextX(x * MM)
                f.SetTextY(fy * MM)
        board.Add(fp)

    all_pads = []
    for ref, lib, fpname, sym, axis, pitch, first, order in PLACES:
        fp = load_fp(lib, fpname)
        fp.SetReference(ref)
        groups = numbered_pads(fp)
        place_strip(ref, fp, groups, axis, pitch, first)
        if order is not None:
            if len(order) != len(groups):
                raise SystemExit(f"{ref}: в порядке {len(order)} выводов, "
                                 f"в футпринте {len(groups)}")
            for group, pinname in zip(groups, order):
                if pinname is None:
                    continue
                netname = rev.get((sym, pinname))
                if netname is None:
                    print(f"ВНИМАНИЕ {ref}.{pinname}: нет такого нета в схеме")
                    continue
                net = get_net(netname)
                for pad in group:
                    pad.SetNet(net)
        for group in groups:
            for p in group:
                all_pads.append((ref, p.GetNumber(),
                                 p.GetPosition().x / MM, p.GetPosition().y / MM))
        board.Add(fp)

    # проверка на пересечения пятаков (разные компоненты ближе 0.5 мм — ошибка)
    bad = []
    for i in range(len(all_pads)):
        for j in range(i + 1, len(all_pads)):
            r1, n1, x1, y1 = all_pads[i]
            r2, n2, x2, y2 = all_pads[j]
            if r1 == r2:
                continue
            d = ((x1 - x2) ** 2 + (y1 - y2) ** 2) ** 0.5
            if d < 0.5:
                bad.append((r1, n1, r2, n2, round(d, 3)))
    if bad:
        print("КОНФЛИКТЫ ПЯТАКОВ:")
        for b in bad:
            print("  ", b)
        raise SystemExit(1)

    out = os.path.join(HERE, "nagra-shield.kicad_pcb")
    board.Save(out)
    print(f"OK: {out} ({len(PLACES)} компонентов, {len(netcache)} нетов, "
          f"{len(all_pads)} пятаков)")


if __name__ == "__main__":
    main()
