#!/bin/bash
cd "$(dirname "$0")/.."   # run from the session folder
S=$(date +%s)
for i in 0 1 2 3; do
  ( /usr/bin/time -v vina --receptor prep/rec.pdbqt \
      --batch $(cat work/chunk_0$i | tr '\n' ' ') --dir work/out \
      --center_x 50.212 --center_y 55.970 --center_z 20.033 \
      --size_x 24 --size_y 24 --size_z 24 \
      --exhaustiveness 8 --cpu 1 --seed 20260203 ) > work/logs/chunk_$i.log 2>&1 &
done
wait
E=$(date +%s)
echo "WALL_SECONDS=$((E-S))" > work/timing.txt
echo "START_UTC=$(date -u -d @$S +%FT%TZ)" >> work/timing.txt
echo "END_UTC=$(date -u -d @$E +%FT%TZ)" >> work/timing.txt
grep -hE 'User time|System time|Elapsed .wall' work/logs/chunk_*.log >> work/timing.txt
ls work/out/*.pdbqt | wc -l >> work/timing.txt
echo DONE >> work/timing.txt
