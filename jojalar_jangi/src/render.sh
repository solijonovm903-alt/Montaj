#!/bin/bash
# usage: render.sh module frames workers   (module: main | hikoya)
M=$1; N=$2; K=$3; dir=frames_$M; rm -rf $dir; mkdir -p $dir
step=$(( (N + K - 1) / K ))
for ((i=0;i<K;i++)); do s=$((i*step)); e=$(( (i+1)*step )); [ $e -gt $N ] && e=$N; node render.js $M $s $e $dir & done
wait
echo done $(ls $dir | wc -l)
