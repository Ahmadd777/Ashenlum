# The tongue of fire, the wick and the dry brush (Design/04_hook.md i; Animation/HANDOFF.md, last section; Art/HANDOFF.md, eleventh delivery).
#   py -3 Docs/Studio/Code/tongue/apply.py out <folder>    only the scripts, to compile outside Unity
#   py -3 Docs/Studio/Code/tongue/apply.py go              into the project, once. Then refresh, TongueBuilder.Build(), AudioBuilder.Build()
import os, sys, re, json, glob, shutil, uuid
H = os.path.dirname(os.path.abspath(__file__)) + '/'; how = sys.argv[1]; files = {}
def find(n): return glob.glob('Assets/**/' + n, recursive=True)[0].replace('\\', '/')
def edit(n, *subs):
    p = find(n); t = files.get(p) or open(p, 'rb').read().decode('utf-8-sig').replace('\r\n', '\n')
    for a, b in subs: assert t.count(a) == 1, (p, t.count(a), a[:90]); t = t.replace(a, b)
    files[p] = t
def whole(n, folder): files[folder + n + '.cs'] = open(H + n + '.cs.txt', encoding='utf-8').read()
whole('FireTongue', 'Assets/Scripts/Pixel/'); whole('BarWick', 'Assets/Scripts/UI/'); whole('DryBrush', 'Assets/Scripts/World/'); whole('TongueBuilder', 'Assets/Editor/')

edit('PixelHero.cs', ('    public void Swing(float aim,', '    // The blow that runs, or ran last.\n    public string Blow => blow;\n\n    public void Swing(float aim,'))
edit('StuckBeak.cs', ('        if (!Stuck) return damage;\n', '        // The fire only licks at it: three times as much is for a blade at the right moment.\n        if (!Stuck || FireTongue.Touching) return damage;\n'))
edit('PlayerCombat.cs',
('        if (weapon != null && weapon.lanceLength > 0f && Stability == StabilityState.Low) ThrowLance(weapon, activeCollider, attackType);\n', '''        if (Stability == StabilityState.Low) {
            bool spear = weapon != null && weapon.lanceLength > 0f;
            if (dots != null) {
                // The spear throws further and harder: there the fire is only the picture of its first four units.
                float tip = FireTongue.Throw(transform, Way(attackType), dots.Blow, weapon != null ? weapon.Id : null, drawing && attackType == AttackType.Side, struck, !spear, groundLayer, filter, hitDamageables);
                if (spear) ThrowLance(weapon, activeCollider, attackType, tip + FireTongue.Length);
            } else if (spear) ThrowLance(weapon, activeCollider, attackType, 0f);
        }
'''),
('    private void ThrowLance(Weapon weapon, Collider2D box, AttackType type) {\n', '''    private Vector2 Way(AttackType type) => type == AttackType.Up ? Vector2.up : type == AttackType.Down ? Vector2.down : Vector2.right * attackDir;

    private void ThrowLance(Weapon weapon, Collider2D box, AttackType type, float seenFrom) {
'''),
('        Vector2 dir = type == AttackType.Up ? Vector2.up : type == AttackType.Down ? Vector2.down : Vector2.right * attackDir;\n        float tip', '        Vector2 dir = Way(type);\n        float tip'),
('        LightFlash.Streak(from, from + dir * length, 0.5f, lowSlashTint);\n', '        if (seenFrom <= 0f) LightFlash.Streak(from, from + dir * length, 0.5f, lowSlashTint);\n        else if (seenFrom < tip + length) LightFlash.Streak((Vector2)transform.position + dir * seenFrom, from + dir * length, 0.5f, lowSlashTint);\n'))
edit('AudioBuilder.cs', ('{ "ColdRoots", 0.1f },\n', '{ "ColdRoots", 0.1f }, { "FireTongue", 0.2f }, { "FlameUp", 0.5f }, { "FlameDown", 0.5f },\n'), ('"DrawCut", "Lance" };', '"DrawCut", "Lance", "FireTongue" };'))

assert how == 'out' or not os.path.exists('Assets/Scripts/Pixel/FireTongue.cs'), 'already in'
for p, t in files.items():
    if how == 'out':
        os.makedirs(sys.argv[2], exist_ok=True); open(os.path.join(sys.argv[2], os.path.basename(p)), 'w', encoding='utf-8', newline='').write(t); continue
    old = open(p, 'rb').read() if os.path.exists(p) else b''; bom = old[:3] == b'\xef\xbb\xbf'
    open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + (t.replace('\n', '\r\n') if b'\r\n' in old else t).encode('utf-8'))
    if not os.path.exists(p + '.meta'): open(p + '.meta', 'w', newline='\n').write('fileFormatVersion: 2\nguid: %s\n' % uuid.uuid4().hex)
if how == 'go':
    A = 'Docs/Studio/Animation/hero/'; W = 'Docs/Studio/Art/dima/life/'; B = 'Docs/Studio/Art/samer/brush/'; T = 'Tools/art/pixel/'
    shutil.copyfile(A + 'FireTongue.png', 'Assets/Resources/Pixel/FireTongue.png'); shutil.copyfile(A + 'FireTongue.json', T + 'FireTongue.json')
    moves = {}
    for i in json.load(open(A + 'FireTongue.json'))['items']: moves.setdefault(i['name'].rsplit('_', 1)[0], []).append(str(i['ms']))
    with open('Assets/Resources/Pixel/Times.txt', 'a', newline='\n') as f: f.writelines(f'FireTongue {m} {" ".join(t)}\n' for m, t in moves.items())
    for src, to in ((W + 'Wick.png', 'Wick'), (B + 'brush_cold.png', 'Brush'), (B + 'brush_tufts.png', 'BrushTufts')): shutil.copyfile(src, f'Assets/Sprites/Pixel/{to}.png')
    j = json.load(open(W + 'Wick.json')); names = [n for n in j['names'] if n]
    json.dump(dict(cw=j['cw'], ch=j['ch'], cols=j['cols'], px=6, py=13, names=names), open(T + 'Wick.json', 'w'))
    json.dump(dict(w=68, h=32, items=[dict(name='brush', x=0, y=0, w=68, h=32, px=0, py=0)]), open(T + 'Brush.json', 'w'))
    json.dump(dict(cw=26, ch=32, cols=14, px=0, py=32, names=[f'{r}_{i}' for r in 'abc' for i in range(14)]), open(T + 'BrushTufts.json', 'w'))
    for w in glob.glob('Docs/Studio/Sound/Effects/*.wav'):
        if re.match(r'(FireTongue|FlameUp|FlameDown)_', os.path.basename(w)): shutil.copyfile(w, 'Assets/Sound/Effects/' + os.path.basename(w))
print(len(files), 'files')
