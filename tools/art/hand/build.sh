#!/bin/bash
# สร้างโมเดลมือใหม่ทั้ง 5 ตัวด้วย Blender (ไม่ต้องเปิดหน้าต่าง): bash tools/art/hand/build.sh
# ใช้ python 3.13 + pip install bpy==5.3.1 numpy pillow (ตั้ง PY= ถ้าอยู่ที่อื่น)
set -e; cd "$(dirname "$0")"; PY=${PY:-python3}; mkdir -p o out
for c in 0 1 2 3 4; do $PY export.py $c out hand$c.blend; done
cp out/hand?_?.bin ../../../art/
node check.js        # สูตรงอนิ้วในเกมต้องตรงกับ Blender (ต่างไม่เกินครึ่งมิลลิเมตร)
