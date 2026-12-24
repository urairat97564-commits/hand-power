#!/bin/bash
# อบภาพในโฟลเดอร์ art/ ใหม่ทั้งหมด (ใช้เฉพาะตอนอยากแก้หน้าตาต้นไม้ ภูเขา ปราสาท เมฆ · ตัวเกมไม่ต้องใช้ไฟล์ในโฟลเดอร์นี้)
# ต้องมี: gcc, python3 + numpy scipy pillow · ใช้: bash bake.sh [plant|tree|mount|castle|sky|all] หรือ bash bake.sh logo Charm-Bold.ttf
cd "$(dirname "$0")"; W=${1:-all}; F="-O3 -march=native -ffast-math -fopenmp"
for p in plant mount castle clouds; do [ $p -nt $p.c ] || gcc $F -o $p $p.c -lm || exit 1; done
one() { ./plant "$1" "$2" "$3" "$4" "$5"; }
if [ $W = plant ] || [ $W = all ]; then      # แผ่นใบไม้ 16 ช่อง: ช่อใบ กิ่งสน เฟิร์น ดอกไม้
  for q in cl_oak:1 cl_small:2 cl_birch:3 cl_cherry:4 cl_maple:8 sprig0:1 sprig1:2 sprig2:3 fern:1 fl_daisy:1 fl_pink:2 fl_red:3 fl_lav:4 fl_bell:5 fl_yel:6 fl_grass:7; do one ${q%:*} ${q#*:} 512 512 b_${q%:*}.raw; done; python3 pack_art.py leaf; fi
if [ $W = tree ] || [ $W = mount ] || [ $W = all ]; then      # ต้นไม้ทั้งต้น (ป่าไกลในเกม และป่าบนภาพภูเขา)
  for q in oak:1:512:oak1 oak:9:512:oak2 birch:2:512:birch maple:5:512:maple cherry:4:512:cherry spruceA:1:256:sA1 spruceA:11:256:sA2 spruceB:2:256:sB1 spruceB:12:256:sB2 spruceC:3:256:sC1 spruceC:13:256:sC2; do IFS=: read k s w o <<< "$q"; one $k $s $w 512 tr_$o.raw; done; python3 pack_art.py tree; fi
if [ $W = mount ] || [ $W = all ]; then ./mount 2560 6 4096 pf && python3 pack_art.py pano pf 4096 80; fi      # ภูเขา 3 ชั้น + น้ำฝนกัดเซาะ + แดด 3 ช่วงเวลา
if [ $W = castle ] || [ $W = all ]; then ./castle 1024 3 cf && python3 pack_art.py castle cf 1024; fi      # ปราสาทบนหน้าผา + แสงหน้าต่างตอนกลางคืน
if [ $W = sky ] || [ $W = all ]; then python3 bake_clouds.py && python3 bake_night.py && cp cloudA.webp cloudB.webp night.webp ../../art/; fi      # เมฆ 16 ก้อน แสง 6 ทิศ · ทางช้างเผือก ดวงจันทร์
if [ $W = logo ]; then python3 logo.py "${2:?ใส่ที่อยู่ไฟล์ฟอนต์ Charm-Bold.ttf (Google Fonts)}" ../../art/logo.webp 1 && python3 rune.py ../../art; fi      # โลโก้ขอบทองเจียระไน (logo.webp + logof.webp = หน้าคริสตัล เกมย้อมสีตามธาตุ) · วงเวท 2 ชั้น
echo "เสร็จแล้ว · อย่าลืมเพิ่มเลข ?v= ใน index.html (ค้นคำว่า artGet) เพื่อให้เบราว์เซอร์โหลดภาพใหม่"
