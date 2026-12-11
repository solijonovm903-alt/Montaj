#!/bin/bash
# encode.sh v audio dur out
ffmpeg -y -v error -framerate 30 -i frames_$1/%05d.jpg -i $2 -filter_complex "[1:a]apad,loudnorm=I=-14:TP=-1.5[a]" -map 0:v -map "[a]" -t $3 -c:v libx264 -preset slow -crf 19 -pix_fmt yuv420p -profile:v high -movflags +faststart -c:a aac -b:a 192k -ar 48000 $4
