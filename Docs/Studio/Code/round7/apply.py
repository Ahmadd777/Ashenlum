# Design/01_maps.md, "After round 6": the lift asks, the lift waits, one danger on the bridge, who hit me.
#   py -3 Docs/Studio/Code/round7/apply.py out <folder>    only the scripts, to compile outside Unity
#   py -3 Docs/Studio/Code/round7/apply.py go              into the project, once. Then refresh, PlaceBuilder.Town(), bake the map
import os, sys, glob, uuid
H = os.path.dirname(os.path.abspath(__file__)) + '/'; how = sys.argv[1]; files = {}
def find(n): return n if '/' in n else glob.glob('Assets/**/' + n, recursive=True)[0].replace('\\', '/')
def edit(n, *subs, many=()):
    p = find(n); t = files.get(p) or open(p, 'rb').read().decode('utf-8-sig').replace('\r\n', '\n')
    for a, b in subs: assert t.count(a) == 1, (p, t.count(a), a[:90]); t = t.replace(a, b)
    for a, b, c in many: assert t.count(a) == c, (p, t.count(a), a[:90]); t = t.replace(a, b)
    files[p] = t
files['Assets/Scripts/Enemy/BlowMark.cs'] = open(H + 'BlowMark.cs.txt', encoding='utf-8').read()

edit('EnemyHitbox.cs', ('                lastHitTime = Time.time;\n', '                lastHitTime = Time.time;\n                if (!push) BlowMark.On(picture);\n'))
edit('Foe.shader', ('        _FlashAmount ("Flash Amount", Range(0, 1)) = 0\n', '        _FlashAmount ("Flash Amount", Range(0, 1)) = 0\n        _BlowAmount ("Its blow landed", Range(0, 1)) = 0\n'),
     many=(('half _FlashAmount, ', 'half _FlashAmount, _BlowAmount, ', 2), ('c.rgb = lerp(c.rgb, 1, _FlashAmount);', 'c.rgb = lerp(lerp(c.rgb, half3(1, 0.478, 0.235), _BlowAmount), 1, _FlashAmount);', 2)))
edit('BasketLift.cs',
('before it goes home")] [SerializeField] private float patience = 2.5f;\n', 'before it goes home")] [SerializeField] private float patience = 2.5f;\n    [Tooltip("It stays up as long as he is higher than this, or he falls through the empty shaft")] [SerializeField] private float homeBelow = 25f;\n'),
('    [Header("He and the knot")]\n\n', '    [Header("He and the knot")]\n'),
('    [Tooltip("Stands in it so long and does nothing: the knot moves once")] [SerializeField] private float nudgeAfter = 4f;\n', '''    [Tooltip("In it for so long, and then again and again, it strains upwards and the rope jerks it back: it wants to go and something holds it")] [SerializeField] private float strainsAfter = 0.5f;
    [SerializeField] private float strainEvery = 1.5f, strainHeight = 0.25f;
'''),
('    private float leftAt, speed, alone;\n', '    private const float Up = 0.3f, Jerk = 0.08f;\n    private float leftAt, speed, alone, strain, strained = -1f;\n    private PlayerHealth him;\n'),
('    private bool jarIn, jarFalls, cut, nudged;\n', '    private bool jarIn, jarFalls, cut;\n'),
('''        if (left.Stood < nudgeAfter) nudged = false;
        else if (!nudged && !cut && !jarIn && !jarFalls && leftAt <= low + 0.05f && knot != null) {
            nudged = true;
            knot.Nudge();
        }
''', '        Strain();\n'),
('        if (alone > patience) want', '        if (alone > patience && HeIsBelow()) want'),
('    private void Place(bool now) {\n        float rightAt = high + low - leftAt;\n', '''    // Only a picture of a pull: the way itself does not change, so the jar may fall at any moment of it.
    private void Strain() {
        float t = left.Stood - strainsAfter, was = strained, goal = 0f;
        strained = t;
        if (t >= 0f && knot != null && !cut && !jarIn && !jarFalls && leftAt <= low + 0.05f) {
            float now = t % strainEvery, before = was < 0f ? -1f : was % strainEvery;
            if (before < 0f || before > now) SoundManager.PlayFrom(SoundId.PanCreak, left.transform.position);
            if (before < Up && now >= Up) knot.Nudge();
            if (now < Up) goal = strainHeight * Mathf.Sin(now / Up * Mathf.PI * 0.5f);
        }
        strain = goal > 0f ? goal : Mathf.MoveTowards(strain, 0f, strainHeight / Jerk * Time.fixedDeltaTime);
    }

    private bool HeIsBelow() {
        if (him == null) him = FindFirstObjectByType<PlayerHealth>();
        return him == null || him.transform.position.y < homeBelow;
    }

    private void Place(bool now) {
        float rightAt = high + low - leftAt;
'''),
('            left.Go(leftAt);\n            right.Go(rightAt);\n', '            left.Go(leftAt + strain);\n            right.Go(rightAt - strain);\n'))

w3 = "dict(kind='foe', id='town_weaver_3', what='Enemies/Town/Weaver', x=104., y=44.), "
edit('Tools/art/pixel/town.py', (w3, ''), ("x=112., y=37.7, zone=[103, 115.5]", "x=112., y=37.7, zone=[110, 115.5]"))
if how == 'go' and os.path.exists('Assets/Scripts/Enemy/BlowMark.cs'): sys.exit('already in')
for p, t in files.items():
    if how == 'out':
        if p.endswith('.cs'): os.makedirs(sys.argv[2], exist_ok=True); open(os.path.join(sys.argv[2], os.path.basename(p)), 'w', encoding='utf-8', newline='').write(t)
        continue
    old = open(p, 'rb').read() if os.path.exists(p) else b''; bom = old[:3] == b'\xef\xbb\xbf'
    open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + (t.replace('\n', '\r\n') if b'\r\n' in old else t).encode('utf-8'))
    if p.startswith('Assets') and not os.path.exists(p + '.meta'): open(p + '.meta', 'w', newline='\n').write('fileFormatVersion: 2\nguid: %s\n' % uuid.uuid4().hex)
if how == 'go':
    import json
    p = 'Tools/art/pixel/place_Town.json'; b = json.load(open(p)); n = len(b['things'])
    b['things'] = [x for x in b['things'] if x.get('id') != 'town_weaver_3']; assert len(b['things']) == n - 1
    for x in b['things']:
        if x.get('id') == 'town_scav_2': x['zone'] = [110, 115.5]
    json.dump(b, open(p, 'w'))
print(len(files), 'files')
