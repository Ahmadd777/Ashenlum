# The door to the Swift stays off the map until he has seen the place where it stands, charts or not. out <folder> | go, once. Then bake the map.
import os, sys
def edit(p, *subs):
    raw = open(p, 'rb').read(); bom = raw[:3] == b'\xef\xbb\xbf'; t = raw.decode('utf-8-sig'); crlf = '\r\n' in t; t = t.replace('\r\n', '\n')
    for a, b in subs:
        assert t.count(a) == 1, (p, t.count(a), a); t = t.replace(a, b)
    if sys.argv[1] == 'out': p = os.path.join(sys.argv[2], os.path.basename(p))
    files.append((p, (b'\xef\xbb\xbf' if bom else b'') + (t.replace('\n', '\r\n') if crlf else t).encode('utf-8')))
files = []
edit('Assets/Scripts/Map/MapData.cs', ('        public string once;\n', '        public string once;\n        // A way out he has to find himself: only where he has been, and no chart tells.\n        public bool secret;\n'))
edit('Assets/Scripts/Map/MapUI.cs', ('            // Ways out are always drawn', '            if (m.secret && (room < 0 || !Known(area, seen, room, m.at))) continue;\n            // Ways out are always drawn'))
edit('Assets/Editor/MapBaker.cs', ('d is RopeWay r ? r.Remembers : "");', 'd is RopeWay r ? r.Remembers : "", d.SceneToLoad == "Swift");'), ('string id, string once = "") {', 'string id, string once = "", bool secret = false) {'), ('once = once });', 'once = once, secret = secret });'))
for p, b in files: open(p, 'wb').write(b)
print(len(files), 'files')
