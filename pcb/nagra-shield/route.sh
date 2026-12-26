#!/usr/bin/env bash
# Пайплайн трассировки платы Nagra-щита: Freerouting -> SES -> плата -> DRC.
#
# Требования:
#   * Java 25 (на Alpine: apk add openjdk25; glibc-тарболл Adoptium на musl не идёт)
#   * jar Freerouting v2.6.0: https://github.com/freerouting/freerouting/releases
#     По умолчанию ищется в /tmp/opencode/freerouting-2.6.0.jar, переопределение: FR_JAR=...
#
# Зачем sed по DSN: Freerouting берёт ширину дорожек из правил самого DSN
# ((width 200) = 0.2 мм) и игнорирует .kicad_pro. Расширяем до 0.6 мм, чтобы
# силовые и моторные неты получили более толстую медь; в теснотах роутер сам
# заужает до 0.2 мм (neck-down), это нормально и DRC пропускает.
set -euo pipefail
cd "$(dirname "$0")"

FR_JAR=${FR_JAR:-/tmp/opencode/freerouting-2.6.0.jar}
WORK=${WORK:-/tmp/opencode}
PRO=nagra-shield.kicad_pro
PCB=nagra-shield.kicad_pcb
RPT=nagra-shield-drc.rpt

[ -f "$FR_JAR" ] || { echo "Нету jar Freerouting: $FR_JAR" >&2; exit 1; }

echo "== 1/4 генератор платы =="
python3 gen_pcb.py

echo "== 2/4 экспорт DSN (ширина 0.2 -> 0.6 мм) =="
python3 - "$PCB" "$WORK/nagra.dsn" <<'EOF'
import sys, pcbnew
ok = pcbnew.ExportSpecctraDSN(pcbnew.LoadBoard(sys.argv[1]), sys.argv[2])
sys.exit(0 if ok else 1)
EOF
sed -i 's/(width 200)/(width 600)/' "$WORK/nagra.dsn"

echo "== 3/4 Freerouting =="
rm -f "$WORK/nagra.ses"
java -jar "$FR_JAR" -de "$WORK/nagra.dsn+$(pwd)/$PRO+$(pwd)/$PCB" \
     -do "$WORK/nagra.ses" --gui.enabled=false --user_data_path="$WORK/frdata" 2>&1 \
  | grep -E "unrouted and|finished with state|Successfully saved" | tail -3

echo "== 4/4 импорт SES + DRC =="
python3 apply_ses.py "$PCB" "$WORK/nagra.ses"
kicad-cli pcb drc -D PROJECTDIR="$(pwd)" "$PCB" >/dev/null 2>&1 || true
echo "--- нарушения DRC по типам:"
grep -E '^\[' "$RPT" | sed 's/:.*//' | sort | uniq -c
grep -E "unconnected items|Footprint errors" "$RPT" | head -4