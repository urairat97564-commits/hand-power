#!/bin/bash
# แก้น้ำหนักกระดูก/เกล็ดอย่างเดียว (ไม่อบลายใหม่): geo → uv → pack → เกม
cd /tmp/claude-0/s/788251548947/scratchpad/dr/src || exit 1
(./geo 0 ../m/body_hi.bin ../m/jaw_hi.bin ../m/hi.geo & ./geo 1 ../m/body_lo.bin ../m/jaw_lo.bin ../m/lo.geo & wait) 2>&1 | grep verts
# uv.py จัดแผ่นใหม่ทุกครั้ง ต้องอบลายใหม่ด้วย (bake) จึงไม่รันที่นี่
(../venv/bin/python pack.py lo ../out $1 & ../venv/bin/python pack.py hi ../out $1 & wait) | cut -c1-120
cp ../out/dragon_* /home/user/hand-power/art/
