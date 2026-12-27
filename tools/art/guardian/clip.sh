# clip.sh ไฟล์.blend ออก.mp4 "กล้อง" ท่า,… → เรนเดอร์สองส่วนพร้อมกันแล้วรวมเป็นวิดีโอ
rm -rf "$2.d"; for p in 0 1; do PART=$p/2 $PY clip.py "$1" "$2" "$3" "$4" > "$2.log$p" 2>&1 & done; wait; for f in "$2".d/*.dup; do [ -e "$f" ] && cp "$(cat "$f")" "${f%.dup}"; done
ffmpeg -v error -y -framerate $((30 / ${STEP:-2})) -i "$2.d/%04d.png" -vf "crop=trunc(iw/2)*2:trunc(ih/2)*2" -c:v libx264 -crf 20 -pix_fmt yuv420p "$2" && [ -s "$2" ] && rm -rf "$2.d" "$2".log?; ls -la "$2"
