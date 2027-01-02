# The Weigher's whole fight: يزن's movement, كريم's mind, باسل's sounds. AFTER minds/apply.py.
#   py -3 Docs/Studio/Code/weigher/apply.py out <base> <folder>    base: what minds/apply.py out wrote; to compile outside Unity
#   py -3 Docs/Studio/Code/weigher/apply.py go                     into the project, once
# Then: cd Tools/art/pixel, py -3 flesh.py; refresh; WeigherBuilder.Build(); AudioBuilder.Build(); test by weigher/README.md
import os, sys, re, json, glob, shutil, uuid
H = os.path.dirname(os.path.abspath(__file__)) + '/'; how = sys.argv[1]; base = sys.argv[2] if how == 'out' else None; files = {}
def find(n): return glob.glob('Assets/**/' + n, recursive=True)[0].replace('\\', '/')
def raw(p):
    b = os.path.join(base, os.path.basename(p)) if base else ''
    return open(b if b and os.path.exists(b) else p, 'rb').read()
def edit(n, *subs):
    p = n if '/' in n else find(n); t = files.get(p) or raw(p).decode('utf-8-sig').replace('\r\n', '\n')
    for a, b in subs: assert t.count(a) == 1, (p, t.count(a), a[:90]); t = t.replace(a, b)
    files[p] = t
def whole(n, p): files[p] = open(H + n + '.cs.txt', encoding='utf-8').read()

whole('Weigher', find('Weigher.cs')); whole('PanPicture', 'Assets/Scripts/Enemy/Town/PanPicture.cs'); whole('SpokenLine', 'Assets/Scripts/UI/SpokenLine.cs'); whole('WeigherBuilder', 'Assets/Editor/WeigherBuilder.cs')

edit('SpriteClips.cs',
('        public bool loop;\n', '''        public bool loop;
        [Tooltip("How long each picture stands. Empty: all equally long, by the number above")] public float[] times;
        [Tooltip("How far it has gone at the end of each picture")] public float[] way;
        [Tooltip("The same pictures while a blow lands on it")] public Sprite[] struck;

        public bool Uneven => times is { Length: > 0 };
        public float Whole {
            get {
                if (!Uneven) return frameTime * frames.Length;
                float all = 0f;
                foreach (float t in times) all += t;
                return all;
            }
        }
'''),
('    private float clock;\n', '    private float clock, whole, struckUntil;\n'),
('        frameTime = length > 0f ? length / next.frames.Length : next.frameTime;\n        clock = 0f;\n', '''        frameTime = length > 0f ? length / next.frames.Length : next.frameTime;
        // Stretched as a whole: what was drawn to stand long still stands longest.
        whole = length > 0f ? length : next.Whole;
        clock = 0f;
'''),
('    private Clip Find(string clip) {\n', '''    // Into the middle of it.
    public void Skip(float seconds) {
        clock += seconds;
        Show();
    }

    public void Struck(float seconds) => struckUntil = Time.time + seconds;

    // How far the clip that runs has carried it after this share of its time.
    public float Way(float share) {
        if (current?.way is not { Length: > 0 } way) return 0f;
        float at = Mathf.Clamp01(share) * current.Whole, before = 0f;
        for (int i = 0; i < way.Length; i++) {
            float time = current.Uneven ? current.times[i] : current.frameTime;
            if (at <= time || i == way.Length - 1) return Mathf.Lerp(before, way[i], time > 0f ? at / time : 1f);
            at -= time;
            before = way[i];
        }
        return before;
    }

    private int Uneven() {
        float all = current.Whole, at = whole > 0f ? clock * all / whole : all;
        if (current.loop) at %= all;
        int i = 0;
        while (i < current.times.Length - 1 && at >= current.times[i]) at -= current.times[i++];
        return Mathf.Min(i, current.frames.Length - 1);
    }

    private Clip Find(string clip) {
'''),
('        int i = frameTime <= 0f ? 0 : Mathf.FloorToInt(clock / frameTime);\n        i = current.loop ? i % n : Mathf.Min(i, n - 1);\n        if (target != null) target.sprite = current.frames[backwards ? n - 1 - i : i];',
'''        int i = frameTime <= 0f ? 0 : Mathf.FloorToInt(clock / frameTime);
        i = current.Uneven ? Uneven() : current.loop ? i % n : Mathf.Min(i, n - 1);
        if (backwards) i = n - 1 - i;
        Sprite[] from = Time.time < struckUntil && current.struck != null && i < current.struck.Length ? current.struck : current.frames;
        if (target != null) target.sprite = from[i];'''))

edit('RegionBoss.cs',
('            Still();\n            clips.Play("idle");\n            Face();\n            int now = Part;\n', '            Still();\n            Ready();\n            int now = Part;\n'),
('                yield return Turns();\n                clips.Play("idle");\n', '                yield return Turns();\n                Ready();\n'),
('    protected virtual IEnumerator Turns() {\n', '''    // Between two moves. Whoever turns round in a picture of its own does not flip here.
    protected virtual void Ready() {
        clips.Play("idle");
        Face();
    }
    protected virtual IEnumerator Turns() {
'''))

edit('MireMotherHealth.cs',
('    public System.Action OnDied;\n', '    public System.Action OnDied;\n    // A blow landed, also the last one.\n    public System.Action OnStruck;\n    // Something is to be seen on it now that a white flash would hide.\n    public bool NoFlash { get; set; }\n'),
('        if (flash != null) StopCoroutine(flash);\n        flash = StartCoroutine(Flash());\n', '''        OnStruck?.Invoke();
        if (!NoFlash) {
            if (flash != null) StopCoroutine(flash);
            flash = StartCoroutine(Flash());
        }
'''))

edit('Scales.cs',
('    public void Slam(int side) {\n', '    // Was he on the other one, and is now in the air?\n    public bool Slam(int side) {\n'),
('        if (!other.Loaded) return;\n', '        if (!other.Loaded) return false;\n'),
('out Rigidbody2D body)) return;\n', 'out Rigidbody2D body)) return false;\n'),
('        body.linearVelocity = new Vector2(body.linearVelocity.x, throwSpeed);\n', '        body.linearVelocity = new Vector2(body.linearVelocity.x, throwSpeed);\n        return true;\n'))

edit('IronWeight.cs',
('    private float along, flight, age;\n', '    private float along, flight, age, loudness = 1f;\n    private bool given;\n'),
('    private Vector2 Place =>', '''    // One she takes off herself at the end. It hurts nobody, nobody knocks it away, and it stays.
    public void Give(Scales on, int side, float along, float time, float loud) {
        Launch(on, null, side, along, time);
        given = true;
        loudness = loud;
        foreach (Collider2D c in GetComponentsInChildren<Collider2D>()) c.enabled = false;
    }

    private Vector2 Place =>'''),
('                Hurt();\n', '                if (!given) Hurt();\n'),
('                if (age > stays) Go(', '                if (!given && age > stays) Go('),
('        SoundManager.PlayFrom(SoundId.Clang, transform.position);\n    }\n\n    private void Hurt()', '        SoundManager.PlayFrom(given ? SoundId.IronLand : SoundId.Clang, transform.position, loudness);\n    }\n\n    private void Hurt()'),
('        if (state == State.Knocked) return false;\n', '        if (given || state == State.Knocked) return false;\n'))

edit('SoundBank.cs', ('    SleeperTwitch, SleeperStir,\n', '''    SleeperTwitch, SleeperStir, WeigherCount, WeigherCountTwo, WeigherOutwitted, WeigherSquatFar, WeigherSquatShortFar, WeigherShadowShort,
    WeigherStep, WeigherTurnQuick, WeigherSpent, WeigherGather, WeigherStuckLong, IronLand, FireTongue,
'''))

edit('SoundManager.cs',
('    private float warnUntil;\n', '''    private float warnUntil, hushUntil;
    // In her fight her warnings are all he has to go by, and her two irons the only thing that rings.
    [Tooltip("The same while the Weigher warns or taps her irons. 0.4 is 8 dB less")] [SerializeField] private float underHers = 0.4f;
    private static readonly HashSet<SoundId> Hers = Named((n) => System.Array.Exists(new[] { "WeigherSquat", "WeigherDraw", "WeigherPeckTell", "WeigherHopTell", "WeigherCount" }, n.StartsWith));
    private SoundId[] plays;
    private float[] fades;
'''),
('        pool = new AudioSource[Mathf.Max(1, voices)];\n', '        pool = new AudioSource[Mathf.Max(1, voices)];\n        plays = new SoundId[pool.Length];\n        fades = new float[pool.Length];\n'),
('    public static void Play(SoundId id) => Instance?.PlayInternal(id, null);\n', '''    public static void Play(SoundId id) => Instance?.PlayInternal(id, null);

    // Faster and as much higher: a warning that got shorter has to end when it strikes.
    public static void Play(SoundId id, float speed) => Instance?.PlayInternal(id, null, 1f, 0f, speed);

    // Takes back what still rings of it.
    public static void Fade(SoundId id, float seconds) {
        if (Instance == null) return;
        for (int i = 0; i < Instance.pool.Length; i++)
            if (Instance.pool[i].isPlaying && Instance.plays[i] == id) Instance.fades[i] = Instance.pool[i].volume / Mathf.Max(0.01f, seconds);
    }

    private void Update() {
        for (int i = 0; i < pool.Length; i++) {
            if (fades[i] <= 0f) continue;
            pool[i].volume -= fades[i] * Time.unscaledDeltaTime;
            if (pool[i].volume > 0f) continue;
            pool[i].Stop();
            fades[i] = 0f;
        }
    }
'''),
('float scale = 1f, float pan = 0f) {\n', 'float scale = 1f, float pan = 0f, float speed = 1f) {\n'),
('        AudioSource s = Take();\n', '        AudioSource s = Take();\n        int voice = System.Array.IndexOf(pool, s);\n        plays[voice] = id;\n        fades[voice] = 0f;\n'),
('        if (Warns.Contains(id)) warnUntil', '''        if (Hers.Contains(id)) hushUntil = Mathf.Max(hushUntil, Time.unscaledTime + (id is SoundId.WeigherCount or SoundId.WeigherCountTwo ? 0.3f : clip.length / speed));
        else if (Hands.Contains(id) && Time.unscaledTime < hushUntil) scale *= underHers;
        else if (Warns.Contains(id)) warnUntil'''),
('        s.pitch = 1f + Random.Range(-entry.pitchVariance, entry.pitchVariance);\n', '        s.pitch = speed * (1f + Random.Range(-entry.pitchVariance, entry.pitchVariance));\n'))

edit('MusicDirector.cs',
('    private void Awake() => SceneManager.sceneLoaded += Arrived;\n', '''    // The track goes, the place stays: whoever won knows it before the gate opens.
    public static void Silence(float fade) {
        if (instance?.track != null) instance.track.FadeTo(0f, fade, false);
    }

    // A hole in the music, for a moment that has to be quiet: 12 dB down, and back.
    public static void Dip() => dipAt = Time.unscaledTime;

    private static float dipAt = -9f;
    private static float Dipped {
        get {
            float t = Time.unscaledTime - dipAt;
            return t < 0.05f ? Mathf.Lerp(1f, 0.25f, t / 0.05f) : t < 0.45f ? 0.25f : Mathf.Lerp(0.25f, 1f, (t - 0.45f) / 0.5f);
        }
    }

    private void Awake() => SceneManager.sceneLoaded += Arrived;
'''),
('        private readonly float loudest;\n', '        private readonly float loudest;\n        private readonly bool tune;\n'),
('            loudest = group ==', '            tune = group == SoundManager.Instance.MusicGroup;\n            loudest = group =='),
('s.volume = Level * Level * loudest;', 's.volume = Level * Level * loudest * (tune ? Dipped : 1f);'))

edit('AudioBuilder.cs',
('{ "WeigherStuck", 0.8f }', '{ "WeigherStuck", 0.3f }, { "WeigherStuckLong", 0.8f }, { "WeigherCount", 1f }, { "WeigherCountTwo", 1f }, { "WeigherStep", 0.1f }, { "WeigherSpent", 0.5f }'),
('"WeigherTurn", "Arrive"', '"WeigherTurn", "WeigherCount", "WeigherOutwitted", "Arrive"'))

t = files.get(find('TownAssets.cs')) or raw(find('TownAssets.cs')).decode('utf-8-sig').replace('\r\n', '\n')
a = t.index('new Dictionary<string, (float, bool)> {\n            ["idle"] = (0.28f, true), ["walk"]'); b = t.index('});', a)
t = t[:a] + 'new Dictionary<string, (float, bool)> { ["idle"] = (0.28f, true) ' + t[b:]
assert t.count('        Debug.Log("[TOWN] the Weigher is ready");') == 1
files[find('TownAssets.cs')] = t.replace('        Debug.Log("[TOWN] the Weigher is ready");', '        WeigherBuilder.Build();\n        Debug.Log("[TOWN] the Weigher is ready");')

edit('Rig.cs', ('                if (clip == "stuck") story +=', '                if (clip == "land") story +='), ('if (clip is "stuck" or "outwitted")', 'if (clip is "land" or "stuck" or "stuck_long" or "outwitted")'))
edit('Tools/art/pixel/flesh.py', ("'Weigher': ('scoop',)", "'Weigher': ('scoop', 'peck', 'peck_b')"), ("SKIP = (", "SKIP = ('WeigherIrons', 'WeigherStraw', "))

assert how == 'out' or 'protected virtual string Choose' in files[find('RegionBoss.cs')], 'minds/apply.py go first'
assert how == 'out' or not os.path.exists('Assets/Editor/WeigherBuilder.cs'), 'already in'
for p, t in files.items():
    if how == 'out':
        if p.endswith('.cs'): os.makedirs(sys.argv[3], exist_ok=True); open(os.path.join(sys.argv[3], os.path.basename(p)), 'w', encoding='utf-8', newline='').write(t)
        continue
    old = open(p, 'rb').read() if os.path.exists(p) else b''; bom = old[:3] == b'\xef\xbb\xbf'
    open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + (t.replace('\n', '\r\n') if b'\r\n' in old else t).encode('utf-8'))
    if p.endswith('.cs') and not os.path.exists(p + '.meta'): open(p + '.meta', 'w', newline='\n').write('fileFormatVersion: 2\nguid: %s\n' % uuid.uuid4().hex)
if how == 'go':
    N = 'Docs/Studio/Animation/foes/'; S = 'Tools/art/pixel/sheets/foes/'
    for n in ('Weigher', 'WeigherIrons', 'WeigherStraw'): shutil.copyfile(N + f'Weigher/{n}.png', f'Assets/Sprites/Pixel/Foes/{n}.png'); shutil.copyfile(N + f'Weigher/{n}.json', S + n + '.json')
    shutil.copyfile(N + 'Clips_weigher.json', S + 'Clips_weigher.json')
    j = json.load(open(N + 'Weigher/Weigher.json')); open(S + 'WeigherBelt.txt', 'w', newline='\n').write(''.join(f"{n} {x - j['px']} {j['py'] - y}\n" for n, (x, y) in j['belt'].items()))
    for w in glob.glob('Docs/Studio/Sound/Effects/*.wav'):
        if re.match(r'(Weigher|Iron|Pan|VoiceWeigher)', os.path.basename(w)): shutil.copyfile(w, 'Assets/Sound/Effects/' + os.path.basename(w))
print(len(files), 'files')
