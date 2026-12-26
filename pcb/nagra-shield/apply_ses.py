#!/usr/bin/env python3
"""Импорт трассировки Freerouting (.ses) в плату и сохранение.

Использование: python3 apply_ses.py [плата.kicad_pcb] [трассировка.ses]
После импорта прогоните DRC: kicad-cli pcb drc -D PROJECTDIR=$PWD nagra-shield.kicad_pcb
"""
import sys

import pcbnew

board_path = sys.argv[1] if len(sys.argv) > 1 else "nagra-shield.kicad_pcb"
ses_path = sys.argv[2] if len(sys.argv) > 2 else "/tmp/opencode/nagra.ses"

board = pcbnew.LoadBoard(board_path)
ok = pcbnew.ImportSpecctraSES(board, ses_path)
if not ok:
    sys.exit(f"ImportSpecctraSES failed: {ses_path}")
n_tracks = len(board.GetTracks())
board.Save(board_path)
print(f"OK: imported {ses_path}; tracks on board: {n_tracks}")