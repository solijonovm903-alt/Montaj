#!/bin/bash
# usage: render.sh v frames workers
v=$1; N=$2; K=$3; dir=frames_$v; rm -rf $dir; mkdir -p $dir
step=$(( (N + K - 1) / K ))
for ((i=0;i<K;i++)); do s=$((i*step)); e=$(( (i+1)*step )); [ $e -gt $N ] && e=$N; node render.js $v $s $e $dir & done
wait
echo done $(ls $dir | wc -l)
