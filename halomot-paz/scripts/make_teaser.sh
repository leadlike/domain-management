#!/usr/bin/env bash
# Usage : scripts/make_teaser.sh video.mp4 teaser.mp4
# Extrait les 35 premières secondes avec fondu de sortie de 2 s.
# -movflags +faststart place l'index au début du MP4 (lecture plus rapide par Meta).
set -euo pipefail
ffmpeg -y -i "$1" -t 35 \
  -vf "fade=t=out:st=33:d=2" \
  -af "afade=t=out:st=33:d=2" \
  -c:v libx264 -preset medium -crf 21 -c:a aac -b:a 192k \
  -movflags +faststart \
  "$2"
