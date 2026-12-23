#!/bin/bash
# Runs a drawing script and renders every sheet it prints: bash Tools/art/draw.sh Tools/art/spires.js Assets/Sprites/Spires
# With a third word it renders on that background into Temp/art instead, to look at.
set -e
node "$1" ${3:-} | while read -r html w h; do
    name=$(basename "$html" .html); out="$2/$name.png"; [ -n "$3" ] && out="Temp/art/$name.png"
    powershell -ExecutionPolicy Bypass -File Tools/art/render.ps1 -Html "$html" -Png "$out" -Width "$w" -Height "$h" -Scale "$(node -p "/Scenery|World/.test('$name') ? 1.5 : 1")" < /dev/null
done
