#!/bin/bash
# v.sh ชื่อ W H az el dist tx ty tz [jaw fov clay]
cd /tmp/claude-0/s/788251548947/scratchpad/dr/src; n=$1; shift; timeout 100 ./view ../o_$n.ppm "$@" && python3 -c "
from PIL import Image; import sys; Image.open('../o_$n.ppm').save('../o_$n.png')"
