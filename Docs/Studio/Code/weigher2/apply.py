# The Weigher after round 7: Design/05_minds.md (b2), with the later numbers (net only throws, middle of the other pan, other side at the rim, 150 life).
#   py -3 Docs/Studio/Code/weigher2/apply.py out <folder>   only the scripts, to compile outside Unity
#   py -3 Docs/Studio/Code/weigher2/apply.py go             into the project, once. Then refresh, WeigherBuilder.Build(), AudioBuilder.Build()
import os, sys, glob, uuid
H = os.path.dirname(os.path.abspath(__file__)) + '/'; how = sys.argv[1]; files = {}
def find(n): return n if '/' in n else glob.glob('Assets/**/' + n, recursive=True)[0].replace('\\', '/')
def edit(n, *subs):
    p = find(n); t = files.get(p) or open(p, 'rb').read().decode('utf-8-sig').replace('\r\n', '\n')
    for a, b in subs: assert t.count(a) == 1, (p, t.count(a), a[:90]); t = t.replace(a, b)
    files[p] = t
def part(n, a, b, new):
    p = find(n); t = files[p]; assert t.count(a) == 1 and t.count(b) == 1, (a, b); i = t.index(a); j = t.index(b); assert i < j; files[p] = t[:i] + new + t[j:]

W = 'Weigher.cs'
edit(W,
('''// Her mind (Docs/Studio/Design/05_minds.md): she counts how he gets away from the lone Drop. One clang of her irons: she has noticed. Two: next time
// she has an answer, and who knows that can fool her. Between the strings she picks by where he stands, so he can call the one he likes.
''', '''// Her mind (Docs/Studio/Design/05_minds.md, b2): she looks how he gets away from the lone Drop, strikes her irons twice, and the very next string is
// her answer: an eye is open under him, and then her shadow leaves him for where he always goes. Who stands still or turns round has fooled her.
// Between these she picks by where he stands, so he can call the one he likes.
'''),
('private float fooledTime = 1.4f;', 'private float fooledTime = 2f;'),
('''    [Tooltip("So far beside him the shadow lies, on the side he always steps to")] [SerializeField] private float lead = 1.5f;
    [Tooltip("So much of the pan has to be left on his other side, or she does not do it")] [SerializeField] private float room = 2f;
''', '''    [Tooltip("So far beside him the shadow goes, to the side he always steps to. No room there: to the other one")] [SerializeField] private float lead = 3.2f;
    [Tooltip("After she has left: so long the eye looks, then the shadow leaves him, and takes so long")] [SerializeField] private float looks = 0.3f, slides = 0.12f;
    [Tooltip("In the air and so fast towards the other pan when she lands: he was crossing")] [SerializeField] private float crossing = 3f;
'''),
('''    private int seen, others = 2;
    private bool warned;
    private string before = "";
    public string Mind => $"{habit} {seen}{(warned ? " warned" : "")}";
''', '''    private int others = 2;
    // taught: her first fall is for him to see what it is. soon: the last one showed her nothing, so she looks again after one string.
    private bool warned, taught, soon;
    private string before = "";
    public string Mind => $"{habit}{(warned ? " warned" : "")}{(taught ? "" : " new")}";
    public int Answers { get; private set; }
    public int Outwitted { get; private set; }
'''),
('        seen = tap = 0;\n        others = 2;\n        warned = fooled = false;\n', '        tap = 0;\n        others = 2;\n        warned = fooled = taught = soon = false;\n        Answers = Outwitted = 0;\n'),
('''    // By where he stands. Every third string is the lone Drop: that is the one she counts.
''', '''    // The Drop she looks at, the Drop that answers it, and then one or two others by where he stands.
'''),
('        if (others >= (Phase == 1 ? 1 : 2)) return "Drop";\n', '        if (warned || others >= (Phase == 1 || soon ? 1 : 2)) return "Drop";\n'),
('        before = move;\n        others =', '        if (move != "Drop") before = move;\n        others ='),
('''                // Who was not taken in by her answer has his opening now, and not after one more.
                if (phase == 3 && !fooled) {
''', '''                // Only who did what she expected gets a second one.
                if (phase == 3 && answered && !fooled) {
'''),
('    private bool fooled, thrown;\n', '    private bool fooled, thrown, answered;\n'))
part(W, '        // Which pan she wants is decided now,', '        // She looks where she will come down.', '''        // Which pan she wants is decided now, and nothing about it changes any more.
        int his = scales.SideOf(player.position.x), want = his;
        answered = counts && warned;
        bool looksOn = counts && taught && !warned, turns = answered && habit == Habit.Cross;
        float aside = !answered || turns ? 0f : habit == Habit.StepRight ? lead : -lead;
        if (counts) taught = true;
        if (turns) want = 1 - his;
        if (answered) Answers++;
        fooled = false;
        tap = 0;

''')
edit(W,
('''        // The shadow is there from the moment she leaves, and she from the same clock: it lies still exactly so long before she lands.
        float x = Aim(aside), lies = Leave + gone + Falls - still;
        bool away = false;
''', '''        // The shadow is there from the moment she leaves, and she from the same clock: it lies still exactly so long before she lands.
        // In an answer it lies under him first, with an eye in it, and then goes ahead of him.
        float x = answered ? On(his, player.position.x) : Aim(0f), lies = Leave + gone + Falls - still, left = 0f;
        bool away = false, ahead = !answered;
        if (answered) {
            Look(his, turns ? want - his : Ahead(aside), turns);
            // The clang at .3 is in the same file.
            SoundManager.Play(SoundId.WeigherEye);
        }
'''),
('''            if (!settled) x = Mathf.MoveTowards(x, Aim(aside), 40f * Time.deltaTime);
            // He has walked over to the other side of it: no answer any more.
            else if (aside != 0f && (x - player.position.x) * aside <= 0f && t - Time.deltaTime < lies) aside = 0f;
            Mark(x, settled ? 1f : 0.55f);
''', '''            if (!ahead && t >= looks) {
                ahead = true;
                aside = Ahead(aside);
                left = x;
                eye.Go(aside != 0f ? aside : want - his);
            }
            // Until it leaves him the eye looks to the side she would take now: decided any earlier, it would lie on a man who stands still at the rim.
            else if (!ahead && !turns && t >= 0.15f) eye.Look(Ahead(aside));
            // So much of the way from his pan to hers it has run: slow out of his feet, slow into its place.
            float gone01 = !answered ? 1f : ahead ? Mathf.Clamp01((t - looks) / slides) : 0f, share = gone01 * gone01 * (3f - 2f * gone01);
            if (!settled) {
                if (answered && gone01 < 1f) x = ahead ? Mathf.Lerp(left, Aim(aside), share) : Mathf.MoveTowards(x, On(his, player.position.x), 40f * Time.deltaTime);
                else x = Mathf.MoveTowards(x, Aim(aside), 40f * Time.deltaTime);
            }
            Mark(x, settled ? 1f : 0.55f);
            if (answered) {
                float top = Mathf.Lerp(scales.Top(his), Floor, share);
                marker.transform.position = new Vector3(x, top + 0.1f, 0f);
                eye.Lie(x, top, gone01 >= 1f, settled);
            }
'''),
('        float stood = player.position.x;\n        scales.Stand', '        float stood = player.position.x;\n        bool leaps = Leaps();\n        scales.Stand'),
('''        bool hit = Life < life, answered = turns || aside != 0f;
        thrown = scales.SideOf(stood) != side;
        // Away from it the old way after all: that is only an ordinary step.
        fooled = answered && !hit && (thrown || !turns && (stood - x) * aside < 0f);
        if (counts) tap = Count(hit, thrown, answered, stood < x);
''', '''        bool hit = Life < life;
        thrown = scales.SideOf(stood) != side || leaps;
        // Away from it the old way after all: that is only an ordinary step.
        fooled = answered && !hit && (turns ? scales.SideOf(stood) != side : thrown || (stood - x) * aside < 0f);
        if (fooled) Outwitted++;
        if (answered) eye.Shut(fooled);
        if (counts) tap = Count(hit, thrown, looksOn, stood < x);
'''))
part(W, '    // Where her shadow belongs on the pan she wants:', '    // His opening after a Drop, counted from the landing.', '''    // In the air and on his way from her pan to the other one.
    private bool Leaps() {
        if (!player.TryGetComponent(out Rigidbody2D body) || !player.TryGetComponent(out PlayerMovement legs) || legs.LastOnGroundTime > 0f) return false;
        float inward = side == 0 ? 1f : -1f;
        return body.linearVelocity.x * inward > crossing && (player.position.x - scales.Centre(side)) * inward > 0f;
    }

    private float On(int pan, float x) => Mathf.Clamp(x, scales.Centre(pan) - Scales.HalfPan + Margin, scales.Centre(pan) + Scales.HalfPan - Margin);

    // The side he always steps to, or the other one when he stands so near the rim that her shadow has no room there.
    private float Ahead(float aside) => aside == 0f || Mathf.Abs(Inside(player.position.x + aside) - player.position.x - aside) < 0.01f ? aside : -aside;

    // Where her shadow belongs on the pan she wants: under him, or ahead of him. In the middle while he is not on it.
    private float Aim(float aside) {
        float x = player.position.x;
        return scales.SideOf(x) != side ? scales.Centre(side) : Inside(x + aside);
    }

    private PanEye eye;
    private void Look(int pan, float way, bool over) {
        if (eye == null) eye = PanEye.Make(scales, eyes, eyeClips);
        eye.Open(On(pan, player.position.x), scales.Top(pan), way, over);
    }

    // How he got away from it. Returns how often she strikes her irons: twice, and then the next string is the answer. So two clangs never lie.
    private int Count(bool hit, bool over, bool looked, bool left) {
        bool fell = player.position.y < Mathf.Min(scales.Top(0), scales.Top(1)) - 3f;
        habit = Habit.None;
        warned = false;
        soon = looked && (hit || fell);
        if (!looked || soon) return 0;
        habit = over ? Habit.Cross : left ? Habit.StepLeft : Habit.StepRight;
        warned = true;
        return 2;
    }

''')
open(H + 'check.txt', 'w').write(files[find(W)]) if how == 'show' else None

edit('ThrowNet.cs',
('// and never the fight, and so that nobody can sit it out down there.\n', '// and never the fight, and so that nobody can sit it out down there: it also breaks a heal he has begun, which used to hold him in it.\n'),
('        if (hero == null || hero.LastOnGroundTime <= 0f) return;\n', '        if (hero == null || hero.LastOnGroundTime <= 0f) return;\n        if (hero.TryGetComponent(out PlayerAbility heal)) heal.Break();\n'))
edit('PlayerAbility.cs',
('    private bool isCharging;\n', '    private bool isCharging, broken;\n'),
('        if (input.HealAbilityHeld) {\n            StartOrContinueCharge();\n        }\n        else {\n', '        if (input.HealAbilityHeld && !broken) {\n            StartOrContinueCharge();\n        }\n        else {\n            broken &= input.HealAbilityHeld;\n'),
('    private void CancelCharge() {\n', '''    // Something threw him out of it. He has to let go of the key before he can try again.
    public void Break() {
        if (!isCharging) return;
        broken = true;
        CancelCharge();
    }

    private void CancelCharge() {
'''))
edit('WeigherBuilder.cs',
('"maxHp", 135);', '"maxHp", 150);'),
('"squatTime", 0.5f, "drawTime", 0.5f);\n', '"squatTime", 0.5f, "drawTime", 0.5f, "fooledTime", 2f, "lead", 3.2f);\n        // From inside her to just before the tip of the bill: between the two nobody is safe. The last of it stays free, in his favour.\n        foreach (EnemyHitbox h in root.GetComponentsInChildren<EnemyHitbox>(true)) {\n            if (h.name != "Scoop") continue;\n            h.transform.localPosition = new Vector3(2.75f, 0.9f, 0f);\n            h.GetComponent<BoxCollider2D>().size = new Vector2(5.5f, 1.6f);\n        }\n'))
edit('TownAssets.cs', ('"maxHp", 135)', '"maxHp", 150)'), ('blow, new Vector2(3.2f, 0.9f), new Vector2(4.4f, 1.6f), 16)', 'blow, new Vector2(2.75f, 0.9f), new Vector2(5.5f, 1.6f), 16)'))
edit('Rig.cs', ('if (doing == "Drop" && warned && part > 1) answers++; }', 'if (doing == "Drop" && warned) answers++; }'),
('''at {N(Spot.x)} {N(Spot.y)}, '{she.Mind}'"); }''', '''at {N(Spot.x)} {N(Spot.y)}, '{she.Mind}', answers {she.Answers}, fooled {she.Outwitted}"); }'''))
exec(open(H + 'eye.py', encoding='utf-8').read())

assert how != 'go' or not os.path.exists('Assets/Scripts/Enemy/Town/PanEye.cs'), 'already in'
for p, t in files.items():
    if how != 'go':
        if p.endswith('.cs'): os.makedirs(sys.argv[2], exist_ok=True); open(os.path.join(sys.argv[2], os.path.basename(p)), 'w', encoding='utf-8', newline='').write(t)
        continue
    old = open(p, 'rb').read() if os.path.exists(p) else b''; bom = old[:3] == b'\xef\xbb\xbf'
    open(p, 'wb').write((b'\xef\xbb\xbf' if bom else b'') + (t.replace('\n', '\r\n') if b'\r\n' in old else t).encode('utf-8'))
    if p.startswith('Assets') and not os.path.exists(p + '.meta'): open(p + '.meta', 'w', newline='\n').write('fileFormatVersion: 2\nguid: %s\n' % uuid.uuid4().hex)
if how == 'go' and 'bring' in globals(): bring()
print(len(files), 'files')
