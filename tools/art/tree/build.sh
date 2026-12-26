#!/bin/bash
# ปั้นต้นไม้ 9 แบบ + พุ่มไม้ 4 แบบ ช่อใบ และเปลือกไม้ใหม่ทั้งหมด → art/trees.bin tleaf.webp bark.webp (คอม) และไฟล์ _s (มือถือ) · ใช้เฉพาะตอนอยากแก้หน้าตาต้นไม้ ตัวเกมไม่ต้องใช้โฟลเดอร์นี้
# ต้องมี: gcc, python3 + numpy scipy pillow pymeshlab (PY=python ที่ลงไว้) · ใช้: bash build.sh [โฟลเดอร์ผลลัพธ์] (ราว 2 นาที)
# ดูตัวอย่างก่อนรวมไฟล์: ./m/prev <แบบ> <0 ใกล้|1 ไกล> <สัดส่วนช่อใบ> กว้าง สูง มุมรอบ มุมเงย ระยะ x y z ภาพ.ppm r g b
#   design.h = ทรงของแต่ละแบบ (ลำต้น กิ่ง ก้อนพุ่ม ราก สีเปลือก) · tree.c = ผิวไม้ต่อเนื่อง + วางช่อใบเรียงตามความสำคัญ · leafart.c = ช่อใบทีละใบจากโมเดล 3 มิติ · barkart.c = เปลือกไม้แกะร่อง
cd "$(dirname "$0")" || exit 1; set -e; export PY=${PY:-python3}; export OUT=$(mkdir -p "${1:-../../../art}" && cd "${1:-../../../art}" && pwd); mkdir -p m o
for p in leafart barkart tree prev; do gcc -O3 -march=native -ffast-math -fopenmp -o m/$p $p.c -lm; done
echo "1/4 ช่อใบ"; g() { while [ $# -gt 0 ]; do ./m/leafart $1 $2 512 o/l_$1.raw > /dev/null 2>&1; shift 2; done; }
g oa 3 ob 5 ma 4 ba 2 oc 12 & g xa 1 ga 2 za 2 ha 1 mb 9 & g ca 1 wa 1 & g cb 3 sl 1 sm 1 & g cc 6 & wait
$PY trim.py oa ob oc ma mb ba xa ga ca cb cc za ha
echo "2/4 เปลือกไม้"; for k in 0 1 2 3; do ./m/barkart $k 512 1024 o/bk$k.raw 2> /dev/null; done
echo "3/4 ปั้นลำต้น กิ่ง ราก"; one() { for k in "$@"; do ./m/tree cards $k m/$k.cd; case $k in bush*) ./m/tree fin $k - 0 m/${k}_0.wd; ./m/tree fin $k - 1 m/${k}_1.wd;; *) ./m/tree mesh $k m/$k.ply .022; $PY lod2.py m/$k.ply m/$k.h.bin 6000; $PY lod2.py m/$k.ply m/$k.l.bin 560; ./m/tree fin $k m/$k.h.bin 0 m/${k}_0.wd; ./m/tree fin $k m/$k.l.bin 1 m/${k}_1.wd;; esac; done; }
one oak1 maple pine1 bush1 > m/a1.txt 2>&1 & one oak2 cher1 pine2 bush2 > m/a2.txt 2>&1 & one cher2 birch bush3 > m/a3.txt 2>&1 & one pine3 bush4 > m/a4.txt 2>&1 & wait
echo "4/4 รวมไฟล์"; $PY pack.py all
echo "เสร็จแล้ว · อย่าลืมเพิ่มเลขของไฟล์ที่เปลี่ยนใน ARTV (index.html) เพื่อให้เบราว์เซอร์โหลดไฟล์ใหม่ · ถ้าทรงพุ่มหรือความสูงเปลี่ยน แก้ตาราง TRD (index.html) ให้ตรงด้วย: ./m/tree info <แบบ>"
