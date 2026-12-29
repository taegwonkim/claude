#!/bin/sh
# 회로도와 BOM 생성, 넷리스트와 PDF 내보내기, 연결 검사 (KiCad 7 kicad-cli 필요)
set -e; cd "$(dirname "$0")"; N=LAN8770_H743_Board
python3 gen_lan8770_board.py
kicad-cli sch export netlist $N/$N.kicad_sch -o $N.net >/dev/null
kicad-cli sch export pdf $N/$N.kicad_sch -o $N.pdf >/dev/null
python3 check_netlist.py $N.net
