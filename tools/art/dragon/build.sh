#!/bin/bash
# ปั้นมังกรเพลิงใหม่ทั้งตัว → art/dragon_h.* (คอม) และ art/dragon_l.* (มือถือ) · ใช้เฉพาะตอนอยากแก้หน้าตามังกร ตัวเกมไม่ต้องใช้โฟลเดอร์นี้
# ต้องมี: gcc, python3 + numpy pillow pymeshlab xatlas (PY=python ที่ลงไว้) · ใช้: bash build.sh [โฟลเดอร์ผลลัพธ์] (ราว 4 นาที)
# ดูตัวอย่างก่อนอบ: ./m/view m/a.ppm กว้าง สูง มุมรอบตัว มุมเงย ระยะ x y z [อ้าปาก มุมกล้อง]
#   shape.h = ทรงตัว หัว คอ · parts.h = เขา ฟัน กรงเล็บ น้ำหนักกระดูก · scales.h = เกล็ดทีละแผ่น · wing.h = ปีกและลายไฟ · skin.h = สีผิว
cd "$(dirname "$0")" || exit 1; set -e; PY=${PY:-python3}; export M=${M:-m}; OUT=$(mkdir -p "${1:-../../../art}" && cd "${1:-../../../art}" && pwd); mkdir -p $M
for p in view mesh geo bake; do gcc -O3 -march=native -ffast-math -fopenmp -o $M/$p $p.c -lm; done
echo "1/5 ปั้นผิวละเอียด"; $M/mesh $M/body.ply body .0026 -4.70 .60 -1.02 .40 1.46; $M/mesh $M/jaw.ply jaw .0018 -.10 .70 -.20 .06 .14
echo "2/5 ลดเหลี่ยม"; $PY lod.py $M/body.ply $M/body_hi.npz 13500 & $PY lod.py $M/body.ply $M/body_lo.npz 3600 & $PY lod.py $M/jaw.ply $M/jaw_hi.npz 2100 full & $PY lod.py $M/jaw.ply $M/jaw_lo.npz 620 full & wait
for x in body_hi body_lo jaw_hi jaw_lo; do $PY n2b.py $M/$x.npz $M/$x.bin; done
echo "3/5 ใส่กระดูก เกล็ด เขา ปีก แล้วคลี่ผิว"; $M/geo 0 $M/body_hi.bin $M/jaw_hi.bin $M/hi.geo; $M/geo 1 $M/body_lo.bin $M/jaw_lo.bin $M/lo.geo; $PY uv.py $M/hi.geo $M/hi.atl 2048 & $PY uv.py $M/lo.geo $M/lo.atl 1024 & wait
echo "4/5 อบลาย"; $M/bake $M/lo.atl $M/lo.raw 2; $M/bake $M/hi.atl $M/hi.raw 2      # คลี่ผิวใหม่ทุกครั้งแผ่นจะวางไม่เหมือนเดิม ต้องอบใหม่ด้วยเสมอ
echo "5/5 รวมไฟล์"; $PY pack.py lo "$OUT" tex; $PY pack.py hi "$OUT" tex
echo "เสร็จแล้ว · อย่าลืมเพิ่มเลขของ dragon_* ใน ARTV (index.html) เพื่อให้เบราว์เซอร์โหลดไฟล์ใหม่"
