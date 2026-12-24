#!/bin/bash
# Ahmad plays on this computer too, and any of the three slots can be his. Before a test run in the editor:
#   bash Tools/watch/saves.sh keep      copies all his saves aside
# and after play mode has stopped:
#   bash Tools/watch/saves.sh back      puts them back and checks every file
S="$USERPROFILE/AppData/LocalLow/TheCompany/Ashenlum"; K="$USERPROFILE/AppData/LocalLow/TheCompany/Ashenlum-kept"
case "$1" in
  keep) [ -e "$K" ] && { echo "a copy is already waiting: run 'back' first"; exit 1; }
        mkdir -p "$K" && cp -p "$S"/save_*.json "$K/" && ls "$K" ;;
  back) [ -e "$K/save_slot.json" ] || { echo "nothing kept"; exit 1; }
        for f in save_run_00 save_run_01 save_run_02 save_slot; do
          # A slot that was empty before the test has to be empty after it.
          if [ -e "$K/$f.json" ]; then cp -p "$K/$f.json" "$S/$f.json"; cmp "$K/$f.json" "$S/$f.json" || exit 1; else rm -f "$S/$f.json"; fi
        done; rm -r "$K"; echo "his saves are back" ;;
  *) echo "keep or back" ;;
esac
