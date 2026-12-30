#!/bin/bash
# slow.sh ein.mov aus.wav [Tempo .85]: langsamer und tiefer wie eine Platte (Stimme sinkt mit), etwas Bass und Hall
T=${3:-.85}; ffmpeg -v error -y -i "$1" -vn -af "aresample=48000,asetrate=48000*$T,aresample=48000,bass=g=3:f=90,aecho=0.9:0.85:60|110:0.12|0.08,alimiter=limit=0.89:level=0" -ac 2 "$2"
