#!/bin/zsh
# Contrôle d'une pub rendue : format, couleurs, durée vs dérush, volume, et 4 images (début, milieu, fin de discours, outro).
# Usage : verifier.sh <projet> NN   -> une ligne de mesures + <projet>/frames/verif_NN.png (à regarder avec Read)
P=${1:A}; n=$2; F="$P/rendu/$n - Purpoza.mp4"; S=$(ls "$P/derush/$n".* | head -1)
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$F"); s=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$S")
v=$(ffprobe -v error -select_streams v -show_entries stream=width,height,r_frame_rate,color_space,color_transfer -of csv=p=0 "$F")
l=$(ffmpeg -nostats -i "$F" -map 0:a -af ebur128=peak=true -f null - 2>&1 | grep -E "^\s+I:" | tail -1 | tr -s ' ')
echo "$n | $v | $(printf %.1f $d) s (dérush $(printf %.1f $s) s + outro) |$l"
for t in 1.5 $(echo "$s/2" | bc -l | cut -c1-6) $(echo "$s-3" | bc -l | cut -c1-6) $(echo "$s+1.5" | bc -l | cut -c1-6); do
  ffmpeg -v error -y -ss $t -i "$F" -frames:v 1 -vf scale=200:-1 "$P/frames/v${n}_$(printf %07.2f $t).png"; done
ffmpeg -v error -y -pattern_type glob -i "$P/frames/v${n}_*.png" -vf tile=4x1 "$P/frames/verif_$n.png"; rm -f "$P"/frames/v${n}_*.png
