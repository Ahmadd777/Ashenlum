cd /c/Users/user/OneDrive/Desktop/Ashenlum; L="$LOCALAPPDATA/Unity/Editor/Editor.log"; s=$1
for i in $(seq 1 30); do e=$(stat -c %Y Library/ScriptAssemblies/Assembly-CSharp-Editor.dll); [ $e -ge $s ] && { sleep 10; echo "compiled $(date +%T)"; exit 0; }; sleep 3; [ $((i%5)) = 0 ] && tail -n 25 "$L" | grep -a "error CS" | sort -u | head -5; done; echo "no new dll"
