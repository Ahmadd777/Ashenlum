#!/bin/bash
# After Playtest.Begin(): waits until no loading window is up, twice in a row. Run in the background.
cd "$(dirname "$0")"; sleep 20
busy() { powershell -ExecutionPolicy Bypass -File win.ps1 | grep -q 32770; }
for i in $(seq 1 120); do busy || { sleep 10; busy || { echo free; exit 0; }; }; sleep 10; done; echo "still busy"; exit 1
