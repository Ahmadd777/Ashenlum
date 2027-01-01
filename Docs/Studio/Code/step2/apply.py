# Design step 2 (Docs/Studio/Design/00_START.md), the two birds and the town's final pictures. From the project folder:
#   py -3 Docs/Studio/Code/step2/apply.py       checks that everything still fits, changes nothing
#   py -3 Docs/Studio/Code/step2/apply.py go    puts it in. Then in Unity: refresh, FirstArea.StepTwo(), world.py Emberfall ground, FirstArea.Paint()
import sys, os, json, glob, shutil, uuid, subprocess
GO = 'go' in sys.argv; HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); bad = 0; files = {}
def find(name): r = glob.glob('Assets/**/' + name, recursive=True); assert len(r) == 1, (name, r); return r[0]
def swap(name, *pairs):
    global bad
    p = find(name); raw = files.get(p) or open(p, encoding='utf-8-sig', newline='').read(); crlf = '\r\n' in raw; t = raw.replace('\r\n', '\n')
    for a, b in pairs:
        n = t.count(a)
        if n != 1: bad += 1; print('!!', name, n, 'times:', a[:90].replace('\n', '|'))
        else: t = t.replace(a, b)
    files[p] = t.replace('\n', '\r\n') if crlf else t

# ---- code
swap('EnemyHitbox.cs',
 ('    [SerializeField] private LayerMask playerLayer;\n', '    [SerializeField] private LayerMask playerLayer;\n    [Tooltip("Only shoves him aside. Costs nothing and gives no safe moment, so the beak still counts")] [SerializeField] private bool push;\n'),
 ('if (player != null && player.TakeDamage(damage, From())) {', 'if (player != null && (push ? player.Shove(From()) : player.TakeDamage(damage, From()))) {'))
swap('PlayerHealth.cs',
 ('    private void ApplyHitRecoil(Vector2 attackerPos) {', '''    // A body that is only in the way. Not a blow: no life, no flash, no safe moment.
    public bool Shove(Vector2 from) {
        if (hp <= 0 || isInvincible) return false;
        SoundManager.PlayFrom(SoundId.Land, transform.position);
        ApplyHitRecoil(from);
        return true;
    }

    private void ApplyHitRecoil(Vector2 attackerPos) {'''))
swap('BasicEnemyAI.cs',
 ('    [SerializeField] private float loseTargetTime = 2f;\n', '    [SerializeField] private float loseTargetTime = 2f;\n    [Tooltip("The first blow is warned of from this far, so that even a runner sees a whole warning. 0: like all others")] [SerializeField] private float firstWarnRange;\n'),
 ('    private float loseTargetTimer;\n', '    private float loseTargetTimer;\n    private bool struck, striking;\n'),
 ('        if (state.IsAttacking) {\n            state.CurrentState = EnemyState.EnemyStateType.Attack;\n            return;\n        }\n', '        if (state.IsAttacking) {\n            state.CurrentState = EnemyState.EnemyStateType.Attack;\n            striking = true;\n            return;\n        }\n        if (striking) struck = true;\n'),
 ('    private void FixedUpdate() {\n        if (state.IsDead) return;\n', '    private float StopRange => struck || firstWarnRange <= 0f ? playerStopCheckRange : firstWarnRange;\n\n    private void FixedUpdate() {\n        if (state.IsDead) return;\n'))
p = find('BasicEnemyAI.cs'); n = files[p].count('distance > playerStopCheckRange'); bad += n != 2; files[p] = files[p].replace('distance > playerStopCheckRange', 'distance > StopRange')
swap('HungryLamp.cs',
 ('    [SerializeField] private int price = 30;\n', '    [SerializeField] private int price = 30;\n    [Tooltip("Never brings him under this. 0: down to the last point")] [SerializeField] private int leaves;\n'),
 ('$"{verb} (costs {price} life)"', 'Cost > 0 ? $"{verb} (takes {Cost} life)" : verb'),
 ('protected override int LifePrice => price;', '''protected override int LifePrice => Cost;

    // The number on the prompt is the number that goes.
    private int Cost {
        get {
            PlayerHealth health = leaves > 0 && Player != null ? Player.GetComponentInParent<PlayerHealth>() : null;
            return health == null ? price : Mathf.Clamp(health.CurrentHP - leaves, 0, price);
        }
    }'''),
 ('        health.Drain(price);\n', '        int cost = Cost;\n        if (cost > 0) health.Drain(cost);\n'))
swap('LampSleeper.cs',
 ('public class LampSleeper : MonoBehaviour {\n', 'public class LampSleeper : MonoBehaviour, IDamageable {\n'),
 ('    [SerializeField] private bool givesWay;\n', '    [SerializeField] private bool givesWay;\n    // The lamp only sets it aglow; a blow of his own opens the way. Needs a collider that can be struck.\n    [SerializeField] private bool byBlow;\n    [SerializeField] private Color aglow = new Color(1f, 0.62f, 0.3f);\n'),
 ('    private void Start() => Finish(HungryLamp.IsLit(lampId));\n', '''    private void Start() {
        Finish(byBlow ? GameManager.Instance.HasSeenEvent(Way) : HungryLamp.IsLit(lampId));
        hot = byBlow && HungryLamp.IsLit(lampId);
    }

    private string Way => lampId + "_way";
    private bool hot, open;

    private void Update() {
        if (!hot || open) return;
        float k = 0.6f + 0.4f * Mathf.Sin(Time.time * 5f);
        for (int i = 0; i < sprites.Length; i++) sprites[i].color = Color.Lerp(colors[i], colors[i] * aglow, k);
    }

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        if (!byBlow || open) return false;
        if (!hot) { SoundManager.PlayFrom(SoundId.Clang, attackerPos); return true; }
        open = true;
        GameManager.Instance.RegisterEvent(Way);
        SoundManager.PlayFrom(SoundId.Ignite, attackerPos);
        StartCoroutine(Change());
        return true;
    }
'''),
 ('        if (id == lampId) StartCoroutine(Change());\n', '        if (id != lampId) return;\n        if (byBlow) hot = true;\n        else StartCoroutine(Change());\n'))
swap('CheckPoint.cs',
 ('    [SerializeField] private int price = 25;\n', '    [SerializeField] private int price = 25;\n    [Tooltip("The first press lights it and no more: somebody beside it has something to say")] [SerializeField] private bool lightFirst;\n'),
 ('Discovered || price <= 0 ? "Rest" :', 'Discovered || price <= 0 && !lightFirst ? "Rest" : lightFirst && price <= 0 ? "Light the fire" :'),
 ('            if (price > 0) return;\n', '            if (lightFirst && giver != null) giver.Heal(giver.MaxHP);\n            if (price > 0 || lightFirst) return;\n'))
swap('GameManager.cs',
 ('        GoToScene(startingScene, "");\n        return true;\n', '        FirstWords.Say();\n        GoToScene(startingScene, "");\n        return true;\n'),
 ('        if (CurrentProfileId < 0 || IsLoading) return;\n        if (PauseManager', '        if (CurrentProfileId < 0 || IsLoading || UIState.CutsceneActive) return;\n        if (PauseManager'))
swap('Lessons.cs',
 ('at = new Vector2(34f, 11f), done = new Vector2(48f, -99f)', 'at = new Vector2(40f, 9.5f), done = new Vector2(48f, -99f)'),
 ('after = "ember_bird", keys', 'after = "hook_seen", keys'),
 ('    [SerializeField] private float gap = 0.3f;\n', '''    [Header("While something hangs over him")]
    [SerializeField] private string upId = "lesson_up";
    [SerializeField] private float upPast = 86f;
    private int ups;

    [Header("From here on nothing is said of healing until he knows why he may want to stay hurt")]
    [SerializeField] private float hushFrom = 140f;
    [SerializeField] private string hushUntil = "hook_seen";

    [SerializeField] private float gap = 0.3f;
'''),
 ('["F"] = "LB" };', '["F"] = "LB", ["W"] = "LS" };'),
 ('    private bool Learned(string id)', '''    private static string said = "";
    private static Vector2 saidAt;
    private static float saidUntil;

    // A line that belongs to a moment and not to a place.
    public static void Say(string what, Vector2 at, float seconds) {
        said = what;
        saidAt = at;
        saidUntil = Time.time + seconds;
    }

    private bool Learned(string id)'''),
 ('        Vector2 me = player.position;\n', '''        Vector2 me = player.position;

        if (Time.time < saidUntil) {
            spot = saidAt;
            line = said;
            keyLine = "";
            return "said";
        }
        if (!Learned(upId)) {
            if (me.x > upPast && me.y < 20f) Learn(upId);
            else if (Overhead(me, out Vector2 bird)) {
                if (showing == upId && input != null && input.AttackPressed && input.LookUpHeld && ++ups >= enough) Learn(upId);
                if (showing != upId) spot = bird + Vector2.up * 2.5f;
                line = "Strike up";
                keyLine = "W LMB";
                return upId;
            }
        }
'''),
 ('        if (!Learned(healId) && health != null', '        if (!Learned(healId) && (me.x < hushFrom || Learned(hushUntil)) && health != null'),
 ('    private bool Alone(Vector2 me) {', '''    private static bool Overhead(Vector2 me, out Vector2 bird) {
        bird = default;
        foreach (FlyingEnemyAI e in FindObjectsByType<FlyingEnemyAI>(FindObjectsSortMode.None)) {
            bird = e.transform.position;
            if (Mathf.Abs(bird.x - me.x) < 2f && bird.y > me.y + 1f && bird.y < me.y + 10f && e.TryGetComponent(out EnemyState s) && s.IsAttacking && !s.IsDead) return true;
        }
        return false;
    }

    private bool Alone(Vector2 me) {'''),
 ('            shown = Mathf.MoveTowards(shown, 1f, Time.deltaTime * fade);', '            // It hangs there for less than a second: its words may not take a third of that to come.\n            shown = Mathf.MoveTowards(shown, 1f, Time.deltaTime * (showing == upId ? fade * 4f : fade));'))
swap('ThroatBuilder.cs', ('new Vector2(168f, -4.75f), 30f);', 'new Vector2(168f, -4.75f), 30f, 24f);'))
swap('PixelWorldBuilder.cs',
 ('    [Serializable] private class Supports { public Support[] supports; }\n', '    [Serializable] private class Supports { public Support[] supports; }\n    [Serializable] private class Extra { public string file; public float[] at, size, follow, anchor; public int order; public string[] frames; public float seconds; }\n    [Serializable] private class Extras { public Extra[] pieces; }\n'),
 ('        // What lies deeper than any picture is one dark colour,', '''        // Single things that belong to the story: a light far away, the first washing of the town.
        string more = "Tools/art/pixel/extras_" + name + ".json";
        if (File.Exists(more)) {
            Transform extras = Group("Extras");
            foreach (Extra e in JsonUtility.FromJson<Extras>(File.ReadAllText(more)).pieces) {
                SpriteRenderer r = Picture(extras, e.file, Art + name + "/" + e.file + ".png", new Vector2(e.at[0], e.at[1]), e.order);
                if (e.size != null && e.size.Length == 2) { r.drawMode = SpriteDrawMode.Tiled; r.size = new Vector2(e.size[0], e.size[1]); }
                if (e.follow != null && e.follow.Length == 2) MireAssets.Set(r.gameObject.AddComponent<ParallaxLayer>(), "follow", new Vector2(e.follow[0], e.follow[1]), "anchor", new Vector2(e.anchor[0], e.anchor[1]));
                if (e.frames == null || e.frames.Length < 2) continue;
                MireAssets.Set(r.gameObject.AddComponent<FarLight>(), "target", r, "each", e.seconds, "frames", e.frames.Select(f => (Object)AssetDatabase.LoadAssetAtPath<Sprite>(Art + name + "/" + f + ".png")).ToArray());
            }
        }
        // What lies deeper than any picture is one dark colour,'''))
swap('PlaceBuilder.cs',
 ('private class Piece { public string file; public float[] at; public int order; public float follow; }', 'private class Piece { public string file; public float[] at, far, anchor; public int order; public float follow, seconds; public string[] frames; }'),
 ('"anchor", new Vector2(p.at[0], p.at[1]));\n', '''"anchor", new Vector2(p.at[0], p.at[1]));
            // Far away it goes along differently sideways and upwards, and is measured from one place where he sees it.
            if (p.far != null && p.far.Length == 2) MireAssets.Set(r.gameObject.AddComponent<ParallaxLayer>(), "follow", new Vector2(p.far[0], p.far[1]), "anchor", new Vector2(p.anchor[0], p.anchor[1]));
            if (p.frames != null && p.frames.Length > 1)
                MireAssets.Set(r.gameObject.AddComponent<FarLight>(), "target", r, "each", p.seconds, "frames", p.frames.Select(f => (Object)Load(f)).ToArray());
'''))
swap('FirstArea.cs',
 ('    [MenuItem("Ashenlum/First area/2 Paint")]\n', open(HERE + '/StepTwo.txt', encoding='utf-8').read() + '\n    [MenuItem("Ashenlum/First area/2 Paint")]\n'))

# ---- round two of playing (Docs/Studio/round2_after.md)
# 2: a wide place is one room in the save, so it counts by the pieces he has really seen.
swap('GameManager.cs',
 ('    public bool HasSeenEvent(string eventId) {', """    // A wide place is one single room. There the map goes by pieces of it, as far as he could see.
    public void VisitPieces(string scene, Vector2 at) {
        if (CurrentProfileId < 0) return;
        bool fresh = false;
        foreach (Vector2 by in MapData.Sight) fresh |= activeRun.visitedRooms.Add(MapData.PieceId(scene, at + by));
        if (fresh) MarkDirty();
    }

    public bool HasSeenEvent(string eventId) {"""))
swap('MapData.cs',
 ('    private static MapData loaded;\n', """    // Rooms bigger than this are told apart by pieces.
    private const float Wide = 2600f;
    private const float PieceWide = 10f, PieceHigh = 8f;
    // The pieces he sees from where he stands: less than the screen, so that a corner is not known before he was near it.
    public static readonly Vector2[] Sight = {
        new(-10f, -8f), new(0f, -8f), new(10f, -8f), new(-10f, 0f), new(0f, 0f), new(10f, 0f), new(-10f, 8f), new(0f, 8f), new(10f, 8f),
    };

    public static string PieceId(string scene, Vector2 at) => $"{scene}#{Mathf.FloorToInt(at.x / PieceWide)},{Mathf.FloorToInt(at.y / PieceHigh)}";

    private static MapData loaded;
"""),
 ('        public int RoomAt(Vector2 p) {\n', """        public bool IsWide(int room) => room >= 0 && rooms[room].area.width * rooms[room].area.height > Wide;

        public int RoomAt(Vector2 p) {
"""))
swap('MapUI.cs',
 ('    private void Update() {\n        ShowHint();\n', '    private void Update() {\n        Look();\n        ShowHint();\n'),
 ('    // DRAWING\n', """    private float lookAt;

    // What he passed is known, piece by piece.
    private void Look() {
        if (Time.time < lookAt || Run == null || data == null || GameManager.Instance.IsLoading) return;
        lookAt = Time.time + 0.3f;
        MapData.Area area = data.Find(SceneManager.GetActiveScene().name);
        GameObject player = area != null ? GameObject.FindGameObjectWithTag("Player") : null;
        if (player != null && area.IsWide(RoomNear(area, player.transform.position))) GameManager.Instance.VisitPieces(area.scene, player.transform.position);
    }

    private static bool Known(MapData.Area area, bool[] seen, int room, Vector2 at) =>
        room >= 0 && seen[room] && (!area.IsWide(room) || Run.visitedRooms.Contains(MapData.PieceId(area.scene, at)));

    // DRAWING
"""),
 ('(room < 0 || !seen[room] && !charts)', '(room < 0 || !Known(area, seen, room, m.at) && !charts)'),
 ('        int found = 0;\n        foreach (bool s in seen) if (s) found++;\n', """        int found = 0, all = 0;
        for (int i = 0; i < area.cells.Length; i++) {
            int room = area.cells[i] - 1;
            if (room < 0) continue;
            all++;
            if (Known(area, seen, room, area.bounds.min + new Vector2(i % area.bounds.width + 0.5f, i / area.bounds.width + 0.5f))) found++;
        }
"""),
 ('{Mathf.RoundToInt(100f * found / Mathf.Max(1, seen.Length))}%', '{Mathf.FloorToInt(100f * found / Mathf.Max(1, all))}%'),
 ('        var px = new Color32[w * S * h * S];\n', """        var px = new Color32[w * S * h * S];
        var met = new bool[w * h];
        for (int i = 0; i < met.Length; i++) met[i] = Known(area, seen, area.cells[i] - 1, area.bounds.min + new Vector2(i % w + 0.5f, i / w + 0.5f));
"""),
 ('return r >= 0 && (seen[r] || charts) ? r : -1;', 'return r >= 0 && (met[y * w + x] || charts) ? r : -1;'),
 ('Color fill = r == inside ? current : seen[r] ? visited : charted;', 'bool was = met[y * w + x];\n                // A wide place is not "here" as a whole: the dot says where he is.\n                Color fill = r == inside && !area.IsWide(r) ? current : was ? visited : charted;'),
 ('Color edge = seen[r] ? outline', 'Color edge = was ? outline'))
# 5: it is said for a while after a blow, and then not again before the next one. Whatever belongs to this place may speak meanwhile.
swap('Lessons.cs',
 ('    private int ups;\n', '    private int ups;\n    private const float HealStays = 7f;\n    private float healSaid;\n    private int lastHp;\n'),
 ('        if (!Learned(healId) && (me.x < hushFrom', '        if (health != null) {\n            if (health.CurrentHP < lastHp) healSaid = 0f;\n            lastHp = health.CurrentHP;\n        }\n        if (showing == healId) healSaid += Time.deltaTime;\n        if (!Learned(healId) && healSaid < HealStays && (me.x < hushFrom'))
# 3: from below he comes up through a basket, like through every other floor here.
swap('PlaceBuilder.cs', ('            MireAssets.Box(go, new Vector2(0f, -0.5f), new Vector2(2.4f, 0.9f), false);\n', '            Through(MireAssets.Box(go, new Vector2(0f, -0.5f), new Vector2(2.4f, 0.9f), false));\n'))

# ---- pictures: (from, to)
copies = []
W = 'Assets/Sprites/Pixel/World/Emberfall/'; A = 'Docs/Studio/Art/samer/'; N = 'Docs/Studio/Animation/'
copies += [(A + 'Emberfall/thorns.png', W + 'thorns.png')] + [(A + f'story/king_light_{i}.png', W + f'king_light_{i}.png') for i in range(3)]
copies += [(A + f'Town/{f}.png', W + f'town_{f}.png') for f in ('washing', 'bell', 'tray', 'rope')]
for f in glob.glob(A + 'Town/*.png'):
    to = 'Assets/Sprites/Pixel/Places/Town/' + os.path.basename(f)
    copies.append((f, to))
copies += [(A + f'story/king_light_{i}.png', f'Assets/Sprites/Pixel/Places/Town/king_light_{i}.png') for i in range(3)]
for f in glob.glob(A + 'Town/throats/*.png'): copies.append((f, 'Assets/Sprites/Pixel/Places/Throats/' + os.path.basename(f)))
P = 'Assets/Sprites/Pixel/People/'
copies += [(N + f'people/{n}.png', P + n + '.png') for n in ('OldBird', 'SleepingBird')]
copies += [(N + f'foes/{n}/{n}.png', f'Assets/Sprites/Pixel/Foes/{n}.png') for n in ('Scavenger', 'Pegion')]
for a, b in copies:
    if not os.path.exists(a): bad += 1; print('!! no', a)

# ---- notes
notes = {}
for n in ('Scavenger', 'Pegion'):
    p = f'Tools/art/pixel/sheets/foes/{n}.json'; old = json.load(open(p)); new = json.load(open(N + f'foes/{n}/{n}.json'))
    for k, v in old.items():
        if k not in new: new[k] = v; print('kept from the old sheet:', n, k, v)
    miss = [x for x in old['names'] if x not in new['names']]
    if miss: bad += 1; print('!! gone from', n, miss)
    notes[p] = new
p = 'Tools/art/pixel/sheets/foes/Clips.json'; clips = json.load(open(p)); fresh = {c['clip']: c for c in json.load(open(N + 'foes/Clips_foes.json'))['items']}; done = 0
for i, c in enumerate(clips['items']):
    if c['clip'] in fresh and c['sheet'] in ('Scavenger', 'Pegion'): clips['items'][i] = fresh[c['clip']]; done += 1
bad += done != 7; notes[p] = clips
ob = json.load(open(N + 'people/OldBird.json')); sb = json.load(open(N + 'people/SleepingBird.json')); sb['px'] = sb['cw'] // 2; sb['py'] = sb['ch']; sb.pop('pivot', None)
notes['Tools/art/pixel/sheets/people/OldBird.json'] = ob; notes['Tools/art/pixel/sheets/people/SleepingBird.json'] = sb
people = [c for f in ('people', 'sleeper') for c in json.load(open(N + f'people/Clips_{f}.json'))['clips'] if c['sheet'] in ('OldBird', 'SleepingBird')]
notes['Tools/art/pixel/sheets/people/Clips.json'] = dict(items=[dict(sheet=c['sheet'], name=c['clip'].split('/')[1], loop=c['loop'], frames=c['frames'], ms=c['time']) for c in people])
p = 'Tools/art/pixel/supports_Emberfall.json'; held = json.load(open(p)); m = len(held['supports']); held['supports'] = [s for s in held['supports'] if s['platform'] != 'Platform 105-109 at -3']; notes[p] = held
if m - len(held['supports']) != 1: bad += 1; print('!! support of the old platform')
notes['Tools/art/pixel/extras_Emberfall.json'] = dict(pieces=[
 dict(file='king_light_0', at=[75.15, 13.2188], order=-59, follow=[.8, .959], anchor=[64, 12.75], frames=['king_light_0', 'king_light_1', 'king_light_2'], seconds=.45),
 dict(file='town_washing', at=[165.8125, 8 - 49 / 16], order=-5), dict(file='town_bell', at=[171.75, 10 - 94 / 16], order=-5),
 dict(file='town_rope', at=[181.9375, -23.5], size=[2 / 16, 33.5], order=-6), dict(file='town_tray', at=[180.375, -12 - 20 / 16], order=-5)])

# The town: ropes that reach what they hang from, a higher roof on the lit house, and the King's light far away.
# Running town.py again writes the old list: then this has to be done again too.
p = 'Tools/art/pixel/place_Town.json'; town = json.load(open(p)); rope = json.load(open(A + 'Town/ropes.json', encoding='utf-8')); rest = town['pieces']; n = len(rest)
if not any(x['file'] == 'king_light_0' for x in rest):
    for new in rope['ropes'] + rope['near']:
        if new.get('was'):
            old = [x for x in rest if x['file'] == new['was'] and max(abs(x['at'][0] - new['at'][0]), abs(x['at'][1] - new['at'][1])) < .05]
            if len(old) != 1: bad += 1; print('!! rope', new, len(old)); continue
            rest.remove(old[0])
    left = [x['file'] for x in rest if x['file'].startswith(('hang_', 'near_dark'))]
    if left: bad += 1; print('!! ropes nobody replaces', left)
    rest += [{k: x[k] for k in ('file', 'at', 'order') } | dict(follow=x.get('follow', 0.)) for x in rope['ropes'] + rope['near']]
    gone = [x for x in rest if x['file'] == 'washing' and x['at'][0] == 18.5]; bad += len(gone) != 1; rest.remove(gone[0])
    rest.append(dict(file='king_light_0', at=[94.64, 42.2687], order=-57, follow=0., far=[.881, .77], anchor=[79.6, 39.8], frames=[f'king_light_{i}' for i in range(3)], seconds=.45))
    # Its higher roof is a picture only: from there he would reach the second bell and skip half of the Bell Line (كريم).
    m = len(town['solids']); town['solids'] = [s for s in town['solids'] if s['name'] != rope['roof']['name']]; bad += m - len(town['solids']) != 1
    notes[p] = town; print('town:', n, 'pictures, then', len(rest))

new = [f for f in glob.glob(HERE + '/*.cs')]; home = {'TimedClips.cs': 'Assets/Scripts/VFX/', 'FarLight.cs': 'Assets/Scripts/VFX/', 'OldBird.cs': 'Assets/Scripts/World/', 'SleepingBird.cs': 'Assets/Scripts/World/', 'HookTold.cs': 'Assets/Scripts/World/', 'FirstWords.cs': 'Assets/Scripts/UI/'}
for f in new:
    d = home[os.path.basename(f)]
    if not os.path.isdir(d): bad += 1; print('!! no folder', d)
print(len(files), 'code files,', len(new), 'new,', len(copies), 'pictures,', len(notes), 'notes,', bad, 'problems')
if bad: sys.exit(1)
if not GO: sys.exit(0)
for p, t in files.items(): open(p, 'w', encoding='utf-8', newline='').write(t)
for f in new:
    to = home[os.path.basename(f)] + os.path.basename(f); shutil.copyfile(f, to)
    if not os.path.exists(to + '.meta'): open(to + '.meta', 'w', newline='\n').write(f'fileFormatVersion: 2\nguid: {uuid.uuid4().hex}\n')
for a, b in copies: os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copyfile(a, b)
for p, v in notes.items(): os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(v, open(p, 'w', newline='\n'))
subprocess.check_call([sys.executable, 'flesh.py'], cwd='Tools/art/pixel')
print('in')
