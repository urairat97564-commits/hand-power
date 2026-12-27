#!/bin/bash
# สร้างเพลงและเสียงธรรมชาติทั้งหมดใหม่ → snd/*.ogg + snd/*.mp3 (ราว 6 นาที)
# ต้องมี: fluidsynth, musescore-general-soundfont-lossless, ffmpeg (libopus, libmp3lame), python3 + numpy scipy mido matplotlib
set -e; cd "$(dirname "$0")"
for p in title day night battle boss sting; do python3 $p.py; done
for n in wind river cricket fauna steps estep ui; do python3 nature.py $n; done
python3 enc.py
