#!/bin/bash
# usage: render.sh frames workers
N=$1; K=$2; dir=frames; rm -rf $dir; mkdir -p $dir
step=$(( (N + K - 1) / K ))
for ((i=0;i<K;i++)); do s=$((i*step)); e=$(( (i+1)*step )); [ $e -gt $N ] && e=$N; node render.js x $s $e $dir & done
wait
echo done $(ls $dir | wc -l)
