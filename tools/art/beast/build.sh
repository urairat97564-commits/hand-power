# ปั้นใหม่ทุกตัว + ท่า + รวมไฟล์: bash build.sh [ปลายทาง]
# ต้องมี Python ที่ลง bpy (Blender) numpy pillow: PY=/ทาง/python bash build.sh ../../../art
P=${PY:-python3}; mkdir -p o
( $P m_dog.py; $P m_deer.py; $P clips.py dog deer ) > o/b1.txt 2>&1 &
( $P m_hound.py; $P m_sheep.py; $P clips.py hound sheep ) > o/b2.txt 2>&1 &
( $P m_cat.py; $P m_rabbit.py; for b in bird duck hen; do $P m_birds.py $b; done; $P clips.py cat rabbit bird duck hen ) > o/b3.txt 2>&1 &
wait; grep -h "Error\|Traceback" o/b?.txt; $P pack.py ${1:-../../../art}
