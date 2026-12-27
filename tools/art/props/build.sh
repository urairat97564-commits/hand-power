#!/bin/bash
# สร้างสถานที่และของตกแต่งทั้งหมดด้วย Blender (ไม่ต้องเปิดหน้าต่าง): bash tools/art/props/build.sh
# ใช้ python 3.13 + pip install bpy==5.3.1 numpy pillow (ตั้ง PY= ถ้าอยู่ที่อื่น) · เปิดดู/แก้เองได้จาก blend/*.blend
# แก้ไฟล์ใน art แล้วต้องเพิ่มเลขรุ่นของไฟล์นั้นใน ARTV (index.html)
set -e; cd "$(dirname "$0")"; PY=${PY:-python3}; mkdir -p o
$PY build.py castle worldtree arch boulder1 boulder2 fstone1 fstone2 skyisle shroomA shroomB shroomC shroomD pier gazebo boat lily tentA tentB campfire watchtower haybale haystack fence scarecrow cart pumpkins crate signpost stump
$PY pack.py ../../../art
# บ้านในหมู่บ้านกับหอคอย → house.bin house_s.bin
$PY hbuild.py && $PY hpack.py ../../../art
