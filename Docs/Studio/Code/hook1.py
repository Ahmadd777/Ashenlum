# The hook, part 1 (Docs/Studio/Design/04_hook.md f1): only code and numbers. Goes in alone, after bundle A was replayed. From the project folder:
#   py -3 Docs/Studio/Code/hook1.py       checks, changes nothing
#   py -3 Docs/Studio/Code/hook1.py go    puts it in. Then:
#     1. Unity: refresh, AudioBuilder.Build(), FirstArea.StepTwo(), FirstArea.Hook()
#     2. py -3 Tools/art/pixel/world.py Emberfall ground     (keep a copy of the old ground pictures: only those round x 184 to 188 may differ)
#     3. Unity: refresh, FirstArea.Paint(), open MainMenu, MapBaker.Bake()
# To play: bird at 100/50/31/30/20/1 life leaves 30/30/30/10/1/1; ten jumps with right held from x 170 to 175.9 all fall and land on the first net;
# one sound HitUnder a swing at 34-66 %; no dark edge and no shake without a blow; Ember only near foes and not with the Weigher; same fights as before.
import sys, glob, shutil, os
GO = 'go' in sys.argv; bad = 0; files = {}
def swap(name, *pairs):
    global bad
    r = glob.glob('Assets/**/' + name, recursive=True); assert len(r) == 1, r
    raw = open(r[0], encoding='utf-8-sig', newline='').read(); t = raw.replace('\r\n', '\n')
    for a, b in pairs:
        if t.count(a) != 1: bad += 1; print('!!', name, t.count(a), 'times:', a[:80])
        t = t.replace(a, b)
    files[r[0]] = t.replace('\n', '\r\n') if '\r\n' in raw else t
def cut(name, start, end):                                # everything from start up to end, which stays
    r = glob.glob('Assets/**/' + name, recursive=True)[0]; t = open(r, encoding='utf-8-sig', newline='').read().replace('\r\n', '\n')
    assert t.count(start) == 1 and t.count(end) == 1, (name, start[:50], t.count(start), t.count(end)); return t[t.index(start):t.index(end)]

# Pause and shake by tier. The pause eats his speed, so the weight comes from sound, spark and shake.
swap('PlayerCombat.cs',
 (cut('PlayerCombat.cs', '    [SerializeField] private float hitPauseTime', '    [Header("Camera Shake")]'),
  '    [Tooltip("Seconds the game stands still: whole, cracked, burning")]\n    [SerializeField] private float[] hitPauses = { 0.03f, 0.04f, 0.05f };\n    [SerializeField] private float[] killPauses = { 0.06f, 0.07f, 0.09f };\n\n'),
 ('    [SerializeField] private float hitShakeAmplitude = 2f;\n', '    [Tooltip("Whole, cracked, burning. A kill shakes by one more")] [SerializeField] private float[] hitShakes = { 1f, 2f, 3.5f };\n'),
 ('    [SerializeField] private float killShakeAmplitude = 3f;\n', ''),
 ('                if (blow) FinishChain(hitTransform.position);\n',
  '                if (blow) FinishChain(hitTransform.position);\n                // Once a swing: under the blow, in the same frame.\n                if (!struck && Stability == StabilityState.Mid) SoundManager.Play(SoundId.HitUnder);\n'),
 ('HitStop(  destroyed ? killPauseTime : hitPauseTime );', 'HitStop((destroyed ? killPauses : hitPauses)[Tier]);'),
 ('    private void ShakeHit(bool isKill) {\n', '    private int Tier => Stability == StabilityState.High ? 0 : Stability == StabilityState.Mid ? 1 : 2;\n\n    private void ShakeHit(bool isKill) {\n'),
 ('killShakeDuration, killShakeAmplitude,', 'killShakeDuration, hitShakes[Tier] + 1f,'),
 ('hitShakeDuration, hitShakeAmplitude,', 'hitShakeDuration, hitShakes[Tier],'))

# The bar tells how much life there is. It no longer shakes the world or darkens its edge: that read as losing.
swap('HealthBar.cs',
 (cut('HealthBar.cs', '    [Header("Pulse Shake")]', '    [Header("Colors")]'), ''),
 (cut('HealthBar.cs', '    [Header("Vignette")]', '    [Header("Settings")]'), ''),
 ('// The bar is also the stability warning: it grows with max HP and drives the screen\n// darkening when you are low, so one script owns both.\n', '// Grows with max HP and changes its colour with the tier. Less life is shown on him and on his blow, not on the edge of the picture.\n'),
 ('    private Vignette vignette;\n    private float pulseTimer;\n    private bool pulseWasRising;\n', ''),
 ('            globalVolume.profile.TryGet(out vignette);\n        if (vignette != null)\n            vignette.color.value = vignetteColor;\n', '            if (globalVolume.profile.TryGet(out Vignette vignette)) vignette.intensity.value = 0f;\n'),
 (cut('HealthBar.cs', '        if (stability == PlayerHealth.StabilityState.High) {\n', '        Color targetColor;\n'), ''),
 ('        Sprite targetIcon;\n        float pulseIntensity;\n        float pulseSpeed;\n', '        Sprite targetIcon;\n'),
 ('                pulseIntensity = 0f;\n                pulseSpeed = 0f;\n', ''),
 ('                pulseIntensity = midPulseIntensity;\n                pulseSpeed = midPulseSpeed;\n', ''),
 ('                pulseIntensity = lowPulseIntensity;\n                pulseSpeed = lowPulseSpeed;\n', ''))
p = glob.glob('Assets/**/HealthBar.cs', recursive=True)[0]; t = files[p].replace('\r\n', '\n'); i = t.index('\n        // Vignette pulse'); t = t[:i] + '    }\n}\n'
files[p] = t.replace('\n', '\r\n') if '\r\n' in files[p] else t

# The bird takes everything over thirty, so she always leaves him burning. Who already burns still pays, but never the last point.
swap('HungryLamp.cs',
 ('    [SerializeField] private string verb = "Feed the lamp";\n', '    [Tooltip("What it takes from him when he has no more than that. Never the last point")] [SerializeField] private int fromLittle = 20;\n    [SerializeField] private string verb = "Feed the lamp";\n'),
 ('            return health == null ? price : Mathf.Clamp(health.CurrentHP - leaves, 0, price);\n',
  '            if (health == null) return price;\n            int life = health.CurrentHP;\n            return life > leaves ? Mathf.Min(price, life - leaves) : Mathf.Clamp(life - 1, 0, fromLittle);\n'))

# The words are gone: he has to feel it. What waited for them still waits for the bird.
swap('HookTold.cs',
 ('Then, and only then, it is said why.', 'The next lesson waits until he has seen that.'),
 ('    [SerializeField] private string line = "Less life. Harder blows.";\n    [SerializeField] private float wait = 1f, stays = 4f, height = 5f;\n', '    [SerializeField] private float wait = 1f;\n'),
 ('            Lessons.Say(line, (Vector2)hero.position + Vector2.up * height, stays);\n', ''))

# The drums of the last third only while somebody is there to fight. Not with the Weigher: her scales go in seven.
swap('MusicDirector.cs',
 ('    private PlayerHealth player;\n', '    private PlayerHealth player;\n    private bool foes;\n    private float lookAt, foesUntil;\n'),
 ('            bool low = player != null && player.CurrentHP > 0 && player.CurrentStabilityState == StabilityState.Low;\n',
  '            bool low = player != null && player.CurrentHP > 0 && player.CurrentStabilityState == StabilityState.Low && FoesNear();\n'),
 ('    // Two sources taking turns,', '''    // Looked up twice a second, and it stays a moment after the last one fell, so it does not flicker between two foes.
    private bool FoesNear() {
        if (Time.unscaledTime < lookAt) return foes;
        lookAt = Time.unscaledTime + 0.5f;
        Vector2 at = player.transform.position;
        Weigher her = FindFirstObjectByType<Weigher>();
        if (her != null && her.Fighting) return foes = false;
        foreach (EnemyState foe in FindObjectsByType<EnemyState>(FindObjectsSortMode.None))
            if (!foe.IsDead && Mathf.Abs(foe.transform.position.x - at.x) < 16f && Mathf.Abs(foe.transform.position.y - at.y) < 9f) { foesUntil = Time.unscaledTime + 3f; break; }
        return foes = Time.unscaledTime < foesUntil;
    }

    // Two sources taking turns,'''))

swap('FirstArea.cs',
 ('        Fill(map, rock, 174, -6, 175, -5);\n', '        Fill(map, rock, 174, -6, 175, -5);\n        // Past the shaft there was a ledge with nothing on it, and a long jump ended there: now it is a wall, and he drops in (01_maps.md E-a2).\n        Fill(map, rock, 184, -6, 188, 9);\n'),
 ('MireAssets.Set(lamp, "price", 40, "leaves", 25);', 'MireAssets.Set(lamp, "price", 70, "leaves", 30);'),
 ('    // Design step 2 (Docs', '''    // The hook, part 1 (Docs/Studio/Design/04_hook.md): her new price, and the two pictures over the whole screen no longer come. Can be run again.
    [MenuItem("Ashenlum/First area/4 Hook one")]
    public static void Hook() {
        var scene = EditorSceneManager.OpenScene(Path);
        foreach (HungryLamp lamp in Object.FindObjectsByType<HungryLamp>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            if (new SerializedObject(lamp).FindProperty("lampId").stringValue == "ember_bird") MireAssets.Set(lamp, "price", 70, "leaves", 30);
        EditorSceneManager.MarkSceneDirty(scene);
        EditorSceneManager.SaveScene(scene);
        const string canvas = "Assets/prefabs/UI/UI Canvas.prefab";
        GameObject ui = PrefabUtility.LoadPrefabContents(canvas);
        foreach (StabilityOverlay o in ui.GetComponentsInChildren<StabilityOverlay>(true)) MireAssets.Set(o, "midAlpha", 0f, "lowAlpha", 0f);
        PrefabUtility.SaveAsPrefabAsset(ui, canvas);
        PrefabUtility.UnloadPrefabContents(ui);
        Debug.Log("[FIRST] hook one");
    }

    // Design step 2 (Docs'''))
swap('AudioBuilder.cs', ('{ "HitDouble", 0.1f },', '{ "HitDouble", 0.1f }, { "HitUnder", 0.06f },'))
wavs = sorted(glob.glob('Docs/Studio/Sound/Effects/HitUnder_*.wav'))
if len(wavs) != 6: bad += 1; print('!! HitUnder:', len(wavs))
print(len(files), 'code files,', len(wavs), 'sounds,', bad, 'problems')
if '--to' in sys.argv:                                    # for a compile outside the project
    d = sys.argv[sys.argv.index('--to') + 1]; os.makedirs(d, exist_ok=True)
    for p, t in files.items(): open(os.path.join(d, os.path.basename(p)), 'w', encoding='utf-8', newline='').write(t)
if bad: sys.exit(1)
if not GO: sys.exit(0)
for p, t in files.items(): open(p, 'w', encoding='utf-8', newline='').write(t)
for f in wavs: shutil.copyfile(f, 'Assets/Sound/Effects/' + os.path.basename(f))
print('in')
