# Нет-таблица шила Nagra (автогенерация: pcb/nagra-shield/gen_schematic.py)

> **Примечание.** В схеме осталась резервная цепь J12 (сервы) — **не используется**:
> тракт пассивный (натяжители + спираль, без сервы и укладчика). Разъём оставлен как запас;
> цепь D12/J12 в схеме можно замкнуть на `no_connect` при запуске генерации.

- **12V**: D1.K, J2.VINP, C1.1, C2.1, J4.VM, C3.1, J11.COM
- **12V_F**: F1.2, D1.A
- **12V_IN**: J1.VINP, F1.1
- **5V**: JP1.B, J6.VDD, R1.1, J12.VCC, J8.VCC, J9.VCC, J4.VDD, JP2.1, JP3.1, U1.+5V, C4.1, J13.HI
- **5V_MP**: J2.VOUTP, JP1.A
- **A0**: U1.A0, J8.VRX
- **A1**: U1.A1, J8.VRY
- **BLA**: J6.BLA, R1.2
- **D10**: U1.D10, J4.EN
- **D12**: U1.D12, J12.SIG
- **D22**: U1.D22, J6.RS
- **D23**: U1.D23, J6.E
- **D24**: U1.D24, J6.D4
- **D25**: U1.D25, J6.D5
- **D26**: U1.D26, J6.D6
- **D27**: U1.D27, J6.D7
- **D30**: U1.D30, J7.ROW0
- **D31**: U1.D31, J7.ROW1
- **D32**: U1.D32, J7.ROW2
- **D33**: U1.D33, J7.ROW3
- **D34**: U1.D34, J7.COL0
- **D35**: U1.D35, J7.COL1
- **D36**: U1.D36, J7.COL2
- **D37**: U1.D37, J7.COL3
- **D4**: U1.D4, J11.R
- **D40**: U1.D40, J9.OUT
- **D43**: U1.D43, J8.SW
- **D5**: U1.D5, J11.G
- **D6**: U1.D6, J11.B
- **D7**: U1.D7, J10.IO
- **D8**: U1.D8, J4.STEP
- **D9**: U1.D9, J4.DIR
- **GND**: J1.VINM, C1.2, C2.2, J2.VINM, J2.VOUTM, J4.GND, J4.GND_2, J6.VSS, J6.BLK, J6.RW, J8.GND, J9.GND, J10.GND, J12.GND, J13.LO, U1.GND, U1.GND_2, C3.2, C4.2, JP2.3, JP3.3
- **MOT_A1**: J4.1A, J5.A1
- **MOT_A2**: J4.1B, J5.A2
- **MOT_B1**: J4.2A, J5.B1
- **MOT_B2**: J4.2B, J5.B2
- **MS1**: J4.MS1, JP2.2
- **MS2**: J4.MS2, JP3.2
- **V0**: J6.VEE, J13.WIP
