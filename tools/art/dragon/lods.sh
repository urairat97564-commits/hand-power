#!/bin/bash
cd /tmp/claude-0/s/788251548947/scratchpad/dr/src; PY=../venv/bin/python; (timeout 100 $PY lod.py ../m/body.ply ../m/body_hi.npz 13500 & timeout 100 $PY lod.py ../m/body.ply ../m/body_lo.npz 3600 & timeout 100 $PY lod.py ../m/jaw.ply ../m/jaw_hi.npz 2100 full & timeout 100 $PY lod.py ../m/jaw.ply ../m/jaw_lo.npz 620 full & wait)
for x in body_hi body_lo jaw_hi jaw_lo; do $PY n2b.py ../m/$x.npz ../m/$x.bin; done
