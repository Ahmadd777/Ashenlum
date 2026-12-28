using System.Collections;
using System.Collections.Generic;
using System.Linq;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEditor.Media;
using UnityEngine;
using UnityEngine.SceneManagement;

// Plays a way through the game from a few lines of text and films it. In play mode (Playtest.Begin first): Route.Play("Temp/route.txt").
//   slot 2 | scene Town | scene Right Right_2 (by that entrance) | put 16 60 | wait 1.5 | film Temp/a.mp4 | stills Temp/a | watch Temp/a.txt | cut (ends film, stills and watch)
//   lack Dash (he does not have it) | win (every boss here falls) | tell (what he owns, who is beaten, which gates are shut) | card (he puts the ability card away) | look 2 (real seconds, also while the game stands)
//   duel 90 (fights the Weigher that long, or until one of them is down) | run 34 | leap 66 | hop 0.4 | hold 1 0.5 | strike 3 | land | cross Town
// What happened stands in <route>.log, a line for every step, and DONE at the end.
public static class Route {
    private const int Wide = 1280, High = 720, Rate = 30, StillEvery = 8;

    private static float way;
    private static bool jump, strike, use, watching;
    private static Rigidbody2D hero;
    private static PlayerMovement movement;
    private static PlayerHealth health;
    private static Camera eye;
    private static MediaEncoder film;
    // The sound of the film, frame by frame, 16 bit: <film>.pcm. While it is taken the loudspeaker is silent.
    private static FileStream heard;
    private static string stills, log;
    private static int frame;
    private static StringBuilder notes;
    private static Coroutine running;

    [UnityEditor.InitializeOnLoadMethod]
    private static void Restore() => UnityEditor.EditorApplication.playModeStateChanged += how => {
        if (how == UnityEditor.PlayModeStateChange.EnteredEditMode && UnityEditor.PlayerSettings.runInBackground) UnityEditor.PlayerSettings.runInBackground = false;
    };

    public static void Play(string file) {
        // Without it the game stands still as soon as another window is in front. It belongs to the test, not to the project: see Restore.
        Application.runInBackground = true;
        log = file + ".log";
        File.WriteAllText(log, "");
        way = 0f;
        jump = strike = watching = false;
        if (running != null) GameManager.Instance.StopCoroutine(running);
        End();
        running = GameManager.Instance.StartCoroutine(Run(File.ReadAllLines(file)));
    }

    // What he owns, who is beaten, which gates of a boss's room are shut.
    private static void Tell() {
        GameRunProfile run = GameManager.Instance.activeRun;
        var s = new StringBuilder("OWNS");
        foreach (AbilityType a in System.Enum.GetValues(typeof(AbilityType))) if (run.IsAbilityUnlocked(a)) s.Append(" " + a);
        s.Append(" | BEATEN " + string.Join(",", run.defeatedBosses) + " | card " + AbilityGetUI.IsOpen + " | bosses here " + Object.FindObjectsByType<RegionBoss>(FindObjectsSortMode.None).Length + " | shut");
        foreach (RegionEncounter e in Object.FindObjectsByType<RegionEncounter>(FindObjectsSortMode.None)) {
            var gates = new UnityEditor.SerializedObject(e).FindProperty("gates");
            for (int i = 0; i < gates.arraySize; i++) if (gates.GetArrayElementAtIndex(i).objectReferenceValue is GameObject g && g.activeInHierarchy) s.Append(" " + i);
        }
        Note(s.ToString());
    }

    private static bool Find() {
        if (hero != null && eye != null) return true;
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        eye = Object.FindFirstObjectByType<Camera>();
        if (p == null || eye == null) return false;
        hero = p.GetComponent<Rigidbody2D>();
        movement = p.GetComponent<PlayerMovement>();
        health = p.GetComponent<PlayerHealth>();
        return true;
    }

    private static float Number(string s) => float.Parse(s, CultureInfo.InvariantCulture);

    private static void Note(string what) {
        if (!Find()) { File.AppendAllText(log, what + " (no hero)\n"); return; }
        Vector2 on = hero.position - (Vector2)eye.transform.position;
        File.AppendAllText(log, $"{what}: {hero.position.x:0.0},{hero.position.y:0.0} speed {hero.linearVelocity.x:0},{hero.linearVelocity.y:0} {(movement.LastOnGroundTime > 0f ? "stands" : "air")} hp {health.CurrentHP} screen {on.x:0.0},{on.y:0.0} still {frame / StillEvery}\n");
    }

    private static IEnumerator Run(string[] lines) {
        PlayerInput.Autoplay = () => new PlayerInput.Scripted { move = new Vector2(way, rise), jump = jump, attack = strike, use = use, dash = dash };
        foreach (string line in lines) {
            string[] w = line.Split(' ');
            switch (w[0]) {
                case "slot": GameManager.Instance.LoadProfile(int.Parse(w[1])); yield return new WaitForSecondsRealtime(5f); break;
                case "scene": hero = null; GameManager.Instance.GoToScene(w[1], w.Length > 2 ? w[2] : ""); yield return new WaitForSecondsRealtime(5f); Find(); break;
                case "put": Find(); hero.position = new Vector2(Number(w[1]), Number(w[2])); hero.linearVelocity = Vector2.zero; break;
                case "wait": yield return new WaitForSeconds(Number(w[1])); break;
                case "film":
                    film = new MediaEncoder(w[1], new VideoTrackAttributes { frameRate = new MediaRational(Rate), width = Wide, height = High, includeAlpha = false, bitRateMode = UnityEditor.VideoBitrateMode.High });
                    Begin();
                    heard = File.Create(w[1] + ".pcm");
                    AudioListener.volume = 1f;
                    AudioRenderer.Start();
                    break;
                case "stills": stills = w[1]; Directory.CreateDirectory(stills); Begin(); break;
                case "watch": watching = true; notes = new StringBuilder(); GameManager.Instance.StartCoroutine(Watch(w[1])); break;
                case "cut": End(); break;
                case "arm": GameManager.Instance.activeRun.equippedWeapon = w.Length > 1 ? UnityEditor.AssetDatabase.LoadAssetAtPath<Weapon>("Assets/Data/Weapons/" + w[1].Replace("_", " ") + ".asset") : null; break;
                case "run": yield return To(Number(w[1])); break;
                case "toking": { Transform k = Object.FindFirstObjectByType<WaxKing>().transform; yield return To(k.position.x + Number(w[1])); yield return new WaitForSeconds(0.2f); way = Mathf.Sign(k.position.x - hero.position.x); yield return new WaitForSeconds(0.05f); way = 0f; } break;
                case "leap": way = Mathf.Sign(Number(w[1]) - hero.position.x); jump = true; yield return To(Number(w[1])); jump = false; yield return Land(); break;
                case "fly": yield return Fly(Number(w[1])); break;
                case "soar": yield return Soar(w[1], Number(w[2]), Number(w[3]), w.Length > 4 ? Number(w[4]) : float.NaN); break;
                case "own": GameManager.Instance.activeRun.SetAbilityUnlocked((AbilityType)System.Enum.Parse(typeof(AbilityType), w[1]), true); break;
                case "leave": yield return Leave(Number(w[1]), w[2]); break;
                case "hop": jump = true; yield return new WaitForSeconds(Number(w[1])); jump = false; break;
                case "climb": yield return Climb(Number(w[1])); break;
                case "slay": yield return Slay(Number(w[1])); break;
                case "mirror": yield return Mirrored(Number(w[1])); break;
                case "spell": yield return Spelled(Number(w[1])); break;
                case "page": yield return Written(Number(w[1])); break;
                case "breath": while (Sleeper.Breath < Number(w[1])) yield return null; break;
                case "hold": way = Number(w[1]); yield return new WaitForSeconds(Number(w[2])); way = 0f; break;
                case "strike": for (int i = 0; i < int.Parse(w[1]); i++) { strike = true; yield return null; yield return null; strike = false; yield return new WaitForSeconds(0.42f); } break;
                case "land": yield return Land(); break;
                case "use": use = true; yield return null; yield return null; use = false; break;
                case "low": health.Drain(health.CurrentHP - int.Parse(w[1])); break;
                case "dash": way = Number(w[1]); yield return null; dash = true; yield return new WaitForSeconds(0.1f); dash = false; yield return new WaitForSeconds(0.25f); way = 0f; break;
                case "full": health.Heal(health.MaxHP); break;
                case "peace": foreach (Foe f in Object.FindObjectsByType<Foe>(FindObjectsSortMode.None)) f.gameObject.SetActive(false); break;
                case "beat": foreach (string b in w[1].Split(',')) GameManager.Instance.activeRun.defeatedBosses.Add(b); break;
                case "forget": foreach (string e in w[1].Split(',')) { GameManager.Instance.activeRun.seenEvents.Remove(e); GameManager.Instance.activeRun.defeatedBosses.Remove(e); } break;
                case "weed": yield return Garden(Number(w[1])); break;
                // A try-out room without an entrance never tells the game that he has arrived.
                case "free": GameManager.Instance.activeRun.isTransitioningScenes = false; break;
                case "wing": yield return Winged(Number(w[1]), "The wing", 164f, 0f); break;
                case "crest": yield return Winged(Number(w[1]), "The crest", 196f, 5f); break;
                case "throat": yield return Swallowed(Number(w[1])); break;
                case "neck": yield return Necked(Number(w[1])); break;
                case "swift": yield return Swifted(Number(w[1]), w.Length > 2 ? (int)Number(w[2]) : 1); break;
                case "balls": yield return Balls(Number(w[1])); break;
                case "road": yield return Roaded(Number(w[1])); break;
                case "king": yield return Crowned(Number(w[1])); break;
                case "duel": yield return Duel(Number(w[1])); break;
                case "lack": GameManager.Instance.activeRun.SetAbilityUnlocked((AbilityType)System.Enum.Parse(typeof(AbilityType), w[1]), false); break;
                case "wound": foreach (RegionBoss b in Object.FindObjectsByType<RegionBoss>(FindObjectsSortMode.None)) for (int i = 0; i < 200 && b.Health.Normalized > Number(w[1]); i++) { b.Health.TakeDamage(3, hero.position); yield return new WaitForSeconds(0.12f); } break;
                case "win": foreach (RegionBoss b in Object.FindObjectsByType<RegionBoss>(FindObjectsSortMode.None)) { b.Health.Holds = 0f; b.Health.TakeDamage(9999, hero.position); } break;
                case "tell": Tell(); break;
                case "ring": Tide.Ring(); break;
                case "eat": yield return Eaten(Number(w[1])); break;
                case "crow": yield return Woken(Number(w[1])); break;
                case "mother": yield return Mothered(Number(w[1])); break;
                case "up": rise = Number(w[1]); break;
                case "mind": yield return Mind(Number(w[1])); break;
                case "card": foreach (AbilityGetUI c in Object.FindObjectsByType<AbilityGetUI>(FindObjectsSortMode.None)) if (AbilityGetUI.IsOpen) c.SendMessage("Close"); break;
                case "look": yield return new WaitForSecondsRealtime(Number(w[1])); break;
                case "cross": while (SceneManager.GetActiveScene().name != w[1]) yield return null; hero = null; yield return null; break;
                default: continue;
            }
            Note(line);
        }
        End();
        PlayerInput.Autoplay = null;
        File.AppendAllText(log, "DONE\n");
    }

    private static float rise;
    private static bool dash;

    // On and on to one side until another place is there around him.
    private static IEnumerator Leave(float side, string to) {
        way = side;
        float t = 0f;
        for (; t < 25f && SceneManager.GetActiveScene().name != to; t += Time.unscaledDeltaTime) yield return null;
        if (t >= 25f) Note("NEVER ARRIVED in " + to);
        hero = null;
        yield return null;
        Find();
    }

    // What do they do around him, for so many seconds?
    private static IEnumerator Mind(float seconds) {
        string said = "";
        int hp = health.CurrentHP;
        for (float t = 0f; t < seconds && hero != null; t += Time.deltaTime) {
            var s = new StringBuilder();
            foreach (Foe f in Object.FindObjectsByType<Foe>(FindObjectsSortMode.None)) {
                if (Mathf.Abs(f.transform.position.x - hero.position.x) > 22f) continue;
                SpriteClips c = f.GetComponentInChildren<SpriteClips>();
                s.Append($" {f.GetType().Name}:{(c != null ? c.Now : "")}");
            }
            if (health.CurrentHP != hp) { Note($"HIT {hp - health.CurrentHP} at {t:0.0} s, money {GameManager.Instance.CurrentLumens}"); hp = health.CurrentHP; }
            if (s.ToString() != said) {
                said = s.ToString();
                var where = new StringBuilder();
                foreach (Foe f in Object.FindObjectsByType<Foe>(FindObjectsSortMode.None)) if (Mathf.Abs(f.transform.position.x - hero.position.x) <= 22f) where.Append($" {f.transform.position.x:0.0},{f.transform.position.y:0.0}");
                Note($"{t:0.0} s water {Tide.Level:0.0} money {GameManager.Instance.CurrentLumens}{said} at{where}");
            }
            yield return null;
        }
    }

    private static IEnumerator To(float x) {
        Find();
        float side = Mathf.Sign(x - hero.position.x), last = hero.position.x, stuck = 0f;
        way = side;
        while (hero != null && (x - hero.position.x) * side > 0f && stuck < 0.6f) {
            yield return null;
            if (hero == null) break;
            stuck = Mathf.Abs(hero.position.x - last) < 0.01f ? stuck + Time.deltaTime : 0f;
            last = hero.position.x;
        }
        way = 0f;
        if (stuck >= 0.6f) Note("STUCK");
    }

    // Reads what she does as a person would, 0.22 s late: off the pan the shadow lies on, at her while she is stuck, over the scoop.
    private static IEnumerator Duel(float most) {
        const float Late = 0.22f;
        Weigher she = Object.FindFirstObjectByType<Weigher>();
        Scales scales = Object.FindFirstObjectByType<Scales>();
        if (she == null || scales == null) { Note("nobody to fight"); yield break; }
        SpriteClips clips = she.GetComponentInChildren<SpriteClips>();
        SpriteRenderer shadow = she.transform.Find("Shadow").GetComponent<SpriteRenderer>();
        string saw = "", now = "";
        float since = 0f, began = Time.time, blow = 0f, said = 0f;
        int hp = health.CurrentHP;
        while (she != null && !she.Health.IsDead && hero != null && health.CurrentHP > 0 && Time.time - began < most) {
            string does = shadow.enabled ? "shadow" : clips.Now;
            if (does != saw) { saw = does; since = 0f; }
            since += Time.deltaTime;
            if (since > Late) now = saw;
            float me = hero.position.x, her = she.transform.position.x, apart = her - me;
            int mine = scales.SideOf(me);
            bool stands = movement.LastOnGroundTime > 0f;
            float to = me;
            if (now == "shadow") { int away = 1 - scales.SideOf(shadow.transform.position.x); to = scales.Centre(away) + (away == 0 ? 3.5f : -3.5f); }
            else if (now == "stuck" || now == "free" || now == "lift" || now == "stagger") to = her - Mathf.Sign(apart) * 1.9f;
            else if (now == "rise" || now == "fall") to = scales.Centre(mine) + (me > scales.Centre(mine) ? -5f : 5f);
            else to = her - Mathf.Sign(apart) * 6f;
            way = Mathf.Abs(to - me) < 0.35f ? 0f : Mathf.Sign(to - me);
            bool gap = scales.SideOf(to) != mine && Mathf.Abs(me - scales.Centre(mine)) > 4.6f;
            jump = (stands && (gap || (now == "scoop" || saw == "scoop") && Mathf.Abs(apart) < 9f)) || !stands && hero.linearVelocity.y > 0f && jump;
            blow -= Time.deltaTime;
            strike = blow <= 0f && Mathf.Abs(apart) < 3.4f && Mathf.Abs(she.transform.position.y + 2f - hero.position.y) < 3.2f;
            // He looks at her before he strikes.
            if (strike) { blow = 0.42f; if (Mathf.Abs(way) < 0.1f) way = Mathf.Sign(apart) * 0.2f; }
            if (health.CurrentHP < hp) { Note($"HIT by {saw} for {hp - health.CurrentHP} at {Time.time - began:0.0} s"); hp = health.CurrentHP; }
            if (Time.time - said > 5f) { said = Time.time; Note($"{Time.time - began:0} s, she {she.Health.CurrentHP} phase {she.Phase} {she.Doing} {clips.Now} pans {scales.Top(0):0.0} {scales.Top(1):0.0} irons {scales.IronsOn(mine)}"); }
            yield return null;
        }
        way = 0f;
        jump = strike = false;
        Note($"DUEL over after {Time.time - began:0.0} s, she {(she == null ? 0 : she.Health.CurrentHP)}");
    }

    // The Lamp Eater: away from the light when it stands still under him, over her when she skims, to the bell when it is down. In the dry street he is behind her,
    // on the side away from the drain, and strikes until she turns on him. He reads all of it 0.22 s late.
    // Up the neck of the standing bird: from one turning vertebra to the next, and he puts out every joint he rides past.
    private static IEnumerator Necked(float most) {
        const float Left = 66.5f, Right = 97.5f;
        TurningBone[] bones = Object.FindObjectsByType<TurningBone>(FindObjectsSortMode.None);
        System.Array.Sort(bones, (a, b) => a.transform.position.y.CompareTo(b.transform.position.y));
        float began = Time.time, best = 0f, ready = 0f, blow = 0f;
        int falls = 0, jumps = 0, stood = -1;
        TurningBone goal = null;
        while (hero != null && Time.time - began < most) {
            float me = hero.position.x, feet = hero.position.y - 0.83f;
            bool stands = movement.LastOnGroundTime > 0f && hero.linearVelocity.y < 1f;
            int on = -1, lit = 0;
            for (int i = 0; i < bones.Length; i++) {
                Vector2 b = bones[i].transform.position;
                if (stands && bones[i].Front && Mathf.Abs(feet - b.y) < 0.6f && Mathf.Abs(me - b.x) < 2.8f) on = i;
                if (Unlit(bones[i]) != null) lit++;
            }
            if (stands && on != stood) {
                if (on < stood) { falls++; Note($"{Time.time - began:0.0} s FELL from {stood} to {on}"); }
                else Note($"{Time.time - began:0.0} s stands on {on}, joints left {lit}");
                stood = on;
                goal = null;
                jump = false;
            }
            best = Mathf.Max(best, feet);
            if (on == bones.Length - 1 && lit == 0) { Note("UP, all joints out"); break; }
            strike = false;
            blow -= Time.deltaTime;
            float want = me;
            if (stands) {
                Transform joint = on >= 0 ? Unlit(bones[on]) : null;
                want = on >= 0 ? bones[on].transform.position.x : 69f;
                if (joint != null) {
                    float gap = joint.position.x - me;
                    want = Mathf.Abs(gap) > 0.5f ? joint.position.x : me - 1.5f;
                    if (Mathf.Abs(gap) > 0.5f && Mathf.Abs(gap) < 2f && blow <= 0f) { strike = true; blow = 0.4f; }
                } else if (on + 1 < bones.Length) {
                    TurningBone next = bones[on + 1];
                    float x = next.transform.position.x, v = next.Velocity.x;
                    bool can = next.Front && Mathf.Abs(v) > 1f && (v > 0f ? Right - x : x - Left) / Mathf.Abs(v) > 1.1f && Mathf.Abs(x + v * 0.55f - me) < 7f;
                    // Nobody jumps in the very moment it becomes possible.
                    ready = can ? ready + Time.deltaTime : 0f;
                    if (ready > 0.12f) { goal = next; jump = true; jumps++; ready = 0f; }
                }
            }
            if (goal != null) {
                want = goal.transform.position.x + goal.Velocity.x * 0.12f;
                if (!stands && hero.linearVelocity.y < 0f) jump = false;
            }
            way = Mathf.Abs(want - me) < 0.35f ? 0f : Mathf.Sign(want - me);
            yield return null;
        }
        way = 0f; jump = strike = false;
        Note($"NECK {Time.time - began:0.0} s, highest {best:0.0}, jumps {jumps}, falls {falls}");
    }

    // Puts out what lies open: he runs at it and strikes on the way.
    private static float blowIn;
    private static float At(Vector2 joint, float me) {
        float gap = joint.x - me;
        strike = false;
        blowIn -= Time.deltaTime;
        if (Mathf.Abs(gap) > 0.4f && Mathf.Abs(gap) < 2.1f && blowIn <= 0f) { strike = true; blowIn = 0.4f; }
        return Mathf.Abs(gap) > 0.4f ? joint.x : me + 1.5f;
    }

    // The wing: he sees where the feather is missing, a moment later he goes there.
    private static IEnumerator Winged(float most, string name, float floor, float low) {
        BirdWing it = GameObject.Find(name).GetComponent<BirdWing>();
        bool crest = low > 0f;
        float began = Time.time, saw = 0f;
        int hp = health.CurrentHP, goal = 0, on = 0;
        while (!it.Out && hero != null && health.CurrentHP > 0 && Time.time - began < most) {
            float me = hero.position.x, feet = hero.position.y - 0.83f, want = me;
            bool stands = movement.LastOnGroundTime > 0f && hero.linearVelocity.y < 1f;
            saw = it.Warns || it.Sweeps ? saw + Time.deltaTime : 0f;
            if (saw > 0.25f) goal = it.Level;
            strike = false;
            // Places from the ground up: floor, sides, middle, sides again. In the crest the floor is no place.
            if (stands) on = feet > floor + 15f ? 3 : feet > floor + 9.5f ? 2 : feet > floor + 4f ? 1 : 0;
            int to = it.Stuck && crest ? 2 : crest ? goal + 1 : goal;
            if (it.Stuck && on == to || it.Stuck && !crest) want = At(it.Joint, me);
            else {
                float near = me < 82f ? 74f : 90f;
                if (on == to) want = to == 0 ? 82f + Mathf.Sign(me - 82f) * 2f : to == 2 ? 82f : near;
                else if (on < to) {
                    want = on == 1 ? 82f : near;
                    if (stands && (on > 0 || Mathf.Abs(me - near) < 2f)) jump = true;
                } else want = on == 2 ? near : 82f + Mathf.Sign(me - 82f) * 1f;
            }
            if (!stands && hero.linearVelocity.y < 0f) jump = false;
            way = Mathf.Abs(want - me) < 0.35f ? 0f : Mathf.Sign(want - me);
            yield return null;
        }
        way = 0f; jump = strike = false;
        Note($"{name} {(it.Out ? "OUT" : "not out")} {Time.time - began:0.0} s, lost {hp - health.CurrentHP}");
    }

    private static IEnumerator Swallowed(float most) {
        BirdThroat it = Object.FindFirstObjectByType<BirdThroat>();
        float began = Time.time, saw = 0f;
        int hp = health.CurrentHP;
        while (!it.Out && hero != null && health.CurrentHP > 0 && Time.time - began < most) {
            float me = hero.position.x, want = me;
            saw = it.Now == BirdThroat.Does.Breathes ? saw + Time.deltaTime : 0f;
            strike = false;
            if (it.Now == BirdThroat.Does.Coughs) want = At(it.Joint, me);
            else if (it.Now == BirdThroat.Does.Burns || saw > 0.3f) want = it.Safe;
            else want = 82f;
            way = Mathf.Abs(want - me) < 0.35f ? 0f : Mathf.Sign(want - me);
            yield return null;
        }
        way = 0f; strike = false;
        Note($"THROAT {(it.Out ? "OUT" : "not out")} {Time.time - began:0.0} s, lost {hp - health.CurrentHP}");
    }

    private static Transform Unlit(TurningBone b) {
        Marrow m = b.GetComponentInChildren<Marrow>();
        return m != null && !m.Woken ? m.transform : null;
    }

    private static IEnumerator Eaten(float most) {
        const float Late = 0.22f;
        LampEater she = Object.FindFirstObjectByType<LampEater>();
        ChainBell bell = Object.FindFirstObjectByType<ChainBell>();
        if (she == null) { Note("nobody to fight"); yield break; }
        SpriteClips clips = she.GetComponentInChildren<SpriteClips>();
        SpriteRenderer light = she.transform.Find("Light in the deep").GetComponent<SpriteRenderer>();
        string saw = "", now = "";
        float since = 0f, began = Time.time, blow = 0f, said = 0f, stillFor = 0f, was = 0f, wetTime = 0f, openTime = 0f;
        int hp = health.CurrentHP, flee = 0, rings = 0, hits = 0, her0 = she.Health.CurrentHP;
        bool rang = false;
        while (she != null && !she.Health.IsDead && hero != null && health.CurrentHP > 0 && Time.time - began < most) {
            float x = she.transform.position.x, me = hero.position.x, apart = x - me, near = Mathf.Abs(apart), side = Mathf.Sign(apart);
            string does = clips.Now == "idle" ? "under" : clips.Now;
            if (does != saw) { saw = does; since = 0f; }
            since += Time.deltaTime;
            if (since > Late) now = saw;
            stillFor = light.enabled && Mathf.Abs(x - was) < 0.2f ? stillFor + Time.deltaTime : 0f;
            was = x;
            if (Tide.Out && !rang) { rings++; Note($"{Time.time - began:0.0} s RING {rings}, she {she.Health.CurrentHP}, he {health.CurrentHP}"); }
            rang = Tide.Out;
            if (!Tide.Out) wetTime += Time.deltaTime;
            bool stands = movement.LastOnGroundTime > 0f, dry = Tide.Dry, open = Tide.Out && (now is "stagger" or "stand" or "walk" or "land" || she.Turning);
            if (open) openTime += Time.deltaTime;
            float want = me, middle = 199f;
            bool leaps = false;
            if (saw != "under" && saw != "rise") flee = 0;
            strike = false;
            blow -= Time.deltaTime;
            if (saw == "under" && stillFor > Late && near < 5f || saw == "rise") {
                // One way, and that he keeps to: the one with more room.
                if (flee == 0) flee = near > 0.8f && Mathf.Abs(me - middle) < 8f ? (int)-side : me > middle ? -1 : 1;
                want = me + 7f * flee * (near < 5f ? 1f : 0f);
            }
            else if (now == "skim" || saw == "back" && near < 9f && since > 0.6f) { want = me; leaps = near < 13f; }
            else if (now == "back") want = x + (x > middle ? -20f : 20f);
            else if ((now == "aim" || now == "peck") && !she.Turning) want = me - side * (near < 10.5f ? 6f : 0f);
            else if (saw == "air") want = me + (me > middle ? -8f : 8f);
            else if (open) want = x - she.Toward * 3.5f;
            else if (!Tide.Out && bell.Low) want = middle - 1.5f;
            else if (dry) want = x - side * 11f;
            foreach (Swell s in Object.FindObjectsByType<Swell>(FindObjectsSortMode.None)) if (Mathf.Abs(s.transform.position.x - me) < 4.5f) leaps = true;
            // Off the plinth: she lies down in the street.
            if (Tide.Out && hero.position.y > she.transform.position.y + 8f && stands) want = me + (me > middle ? 6f : -6f);
            way = Mathf.Abs(want - me) < 0.4f ? 0f : Mathf.Sign(want - me);
            // Under the bell he jumps and strikes at the height of it.
            bool atBell = !Tide.Out && bell.Low && !open && Mathf.Abs(me - middle) < 2.2f && saw != "rise";
            if (atBell) leaps = true;
            jump = stands && leaps || !stands && hero.linearVelocity.y > 0f && jump;
            if (atBell && hero.position.y > 26.4f && blow <= 0f) { strike = true; way = Mathf.Sign(middle - me) * 0.2f; blow = 0.42f; }
            // Wrong side of her: over her back.
            if (open && side * she.Toward < 0f && near < 7f && now != "stagger") leaps = true;
            if (open && near < 5.4f && blow <= 0f) { strike = true; blow = 0.42f; if (Mathf.Abs(way) < 0.1f) way = side * 0.2f; }
            if (she.Health.CurrentHP < her0) { hits++; her0 = she.Health.CurrentHP; }
            if (health.CurrentHP < hp) { Note($"HIT by {saw} for {hp - health.CurrentHP} at {Time.time - began:0.0} s, {near:0.0} apart"); hp = health.CurrentHP; }
            if (Time.time - said > 5f) { said = Time.time; Note($"{Time.time - began:0} s, she {she.Health.CurrentHP} phase {she.Phase} {she.Doing} {clips.Now} at {x:0.0},{she.transform.position.y:0.0} water {Tide.Level:0.0} bell {(bell.Low ? "low" : "up")} hits {hits} open {openTime:0.0}"); }
            yield return null;
        }
        way = 0f;
        jump = strike = false;
        Note($"DUEL over after {Time.time - began:0.0} s, she {(she == null ? 0 : she.Health.CurrentHP)}, {rings} rings, {hits} hits, open {openTime:0.0} s, water {wetTime:0} s");
    }

    private static float seen, press, struck;
    private static string sawUp = "";
    private static StepKite goal;

    // From kite to kite: off the one that shivers, away from where the air runs up, over her when she comes through, and next to her when she hangs still.
    private static void InTheAir(Matriarch she, string now) {
        string all = she.Doing + now;
        if (all != sawUp) { sawUp = all; seen = 0f; }
        seen += Time.deltaTime;
        Vector2 me = hero.position, her = she.transform.position;
        StepKite[] up = StepKite.All.Where(k => k != null && k.Up).ToArray();
        StepKite mine = up.FirstOrDefault(k => k.Carries);
        StepKite Nearest(Vector2 to, System.Func<StepKite, bool> fits) => up.Where(fits).OrderBy(k => Vector2.Distance(k.transform.position, to)).FirstOrDefault();
        bool stands = movement.LastOnGroundTime > 0f, hangs = now == "fly" && Mathf.Abs(her.x - she.Look.x) < 18f && Mathf.Abs(her.y - me.y) < 8f && seen > 0.22f, leaps = false;
        DivingKite[] young = Object.FindObjectsByType<DivingKite>(FindObjectsSortMode.None);
        if (goal == null || !goal.Up) goal = mine != null ? mine : Nearest(me + Vector2.down * 2f, k => true);
        if (hangs && (stands || goal == null)) goal = Nearest(her + Vector2.up * 1.6f, k => !k.Shivers) ?? goal;
        if (mine != null && mine.Shivers && goal == mine) goal = Nearest(me, k => k != mine && !k.Shivers) ?? goal;
        if (she.Doing == "Rise" && !hangs && seen > 0.75f && mine != null && goal == mine) goal = Nearest(me, k => k != mine && Mathf.Abs(k.transform.position.x - me.x) > 4.5f) ?? goal;
        if (she.Doing == "Young" && young.Length >= up.Length - 1 && young.Length > 0) goal = up.OrderByDescending(k => young.Min(y => Mathf.Abs(y.Lands - k.transform.position.x))).First();
        if (she.Doing == "Pass" && now == "swoop" && Mathf.Abs(her.x - me.x) < 13f && Mathf.Abs(her.x - me.x) > 3f && stands) leaps = true;
        float gx = goal != null ? goal.transform.position.x : she.Look.x, side = Mathf.Sign(her.x - me.x), apart = Mathf.Abs(her.x - me.x);
        if (goal != null && goal == mine && hangs) gx += Mathf.Clamp(her.x - gx, -1.5f, 1.5f);
        if (stands && goal != null && goal != mine) leaps = true;
        if (leaps && stands && press < -0.1f) press = 0.34f;
        press -= Time.deltaTime;
        way = Mathf.Abs(gx - me.x) < 0.4f ? 0f : Mathf.Sign(gx - me.x);
        // Wings when it is far.
        jump = press > 0f || !stands && press < -0.05f && hero.linearVelocity.y < 0f && Mathf.Abs(gx - me.x) > 3f && goal != null && me.y > goal.Top;
        strike = false;
        struck -= Time.deltaTime;
        if (now != "swoop" && apart < 4.6f && Mathf.Abs(her.y + 3f - me.y) < 3.6f && struck <= 0f) { strike = true; struck = 0.42f; if (Mathf.Abs(way) < 0.1f) way = side * 0.2f; }
        DivingKite stuck = young.FirstOrDefault(y => y.Stuck && Mathf.Abs(y.transform.position.x - me.x) < 2.6f && Mathf.Abs(y.transform.position.y - me.y) < 2.5f);
        if (stuck != null && struck <= 0f) { strike = true; struck = 0.42f; way = Mathf.Sign(stuck.transform.position.x - me.x) * 0.2f; }
    }

    // The Waker: back when he leans back, away from where he comes down, over the fires, at him whenever he is stuck, open or down, and never
    // under a hammer whose plate is lit. He reads all of it 0.22 s late.
    // Against the Matriarch, as somebody does who has read what she shows him, a fifth of a second late.
    private static IEnumerator Mothered(float most) {
        const float Late = 0.22f;
        Matriarch she = Object.FindFirstObjectByType<Matriarch>();
        if (she == null) { Note("nobody to fight"); yield break; }
        SpriteClips clips = she.GetComponentInChildren<SpriteClips>();
        string saw = "", now = "";
        float since = 0f, began = Time.time, blow = 0f, said = 0f, held = 0f;
        int hp = health.CurrentHP, hers = she.Health.CurrentHP, hits = 0, loose = 0;
        while (she != null && !she.Health.IsDead && hero != null && health.CurrentHP > 0 && Time.time - began < most) {
            if (she.Aloft) {
                if (she.Health.CurrentHP < hers) { hits++; hers = she.Health.CurrentHP; }
                if (health.CurrentHP < hp) { Note($"HIT by {clips.Now} for {hp - health.CurrentHP} at {Time.time - began:0.0} s, she {she.Doing}, he {hero.position.x - she.Look.x:0.0},{hero.position.y - she.Look.y:0.0}"); hp = health.CurrentHP; }
                if (Time.time - said > 5f) { said = Time.time; Note($"{Time.time - began:0} s, she {she.Health.CurrentHP} phase {she.Phase} {she.Doing} {clips.Now} he {hero.position.x - she.Look.x:0.0},{hero.position.y - she.Look.y:0.0} hits {hits}"); }
                InTheAir(she, clips.Now);
                yield return null;
                continue;
            }
            float x = she.transform.position.x, me = hero.position.x, apart = x - me, near = Mathf.Abs(apart), side = Mathf.Sign(apart), up = she.transform.position.y - 76f;
            if (clips.Now != saw) { saw = clips.Now; since = 0f; }
            since += Time.deltaTime;
            if (since > Late) now = saw;
            bool stands = movement.LastOnGroundTime > 0f, open = now is "bound" or "stagger" or "land" or "beat";
            float want = open ? x - side * 2.6f : now == "aim" ? x - side * 9f : x - side * 6f;
            // The hook goes where he was: he runs in under it.
            if (now == "aim" && since > 0.7f || now == "throw") want = x - side * 2.6f;
            if (now == "swoop" || up > 2f) want = Mathf.Clamp(me, 82f, 108f);
            bool leaps = now == "swoop" && near < 13f && near > 3f && up < 1f && she.Doing == "Swoop" && Mathf.Abs(x - 95f) < 24f;
            foreach (GaleStone s in Object.FindObjectsByType<GaleStone>(FindObjectsSortMode.None)) {
                float d = s.transform.position.x - me, h = s.transform.position.y - 76f;
                if (h < 1.6f && Mathf.Abs(d) < 5f && Mathf.Abs(d) > 1f && now == "beat") leaps = true;
                if (h > 4.5f && Mathf.Abs(d) < 2f) want = me - Mathf.Sign(d) * 3.4f;
            }
            foreach (DivingKite k in Object.FindObjectsByType<DivingKite>(FindObjectsSortMode.None)) {
                float line = k.transform.position.y > 80f ? k.transform.position.x - (k.transform.position.y - 76.9f) * 0.25f * (k.transform.position.x > 95f ? 1f : -1f) : k.transform.position.x, d = line - me;
                if (k.transform.position.y > 80f && Mathf.Abs(d) < 1.9f) want = me - Mathf.Sign(d) * 2.6f;
                else if (k.transform.position.y < 78f && Mathf.Abs(d) < 5f && up > 2f) { want = line - Mathf.Sign(d) * 1.6f; if (Mathf.Abs(d) < 2.2f && blow <= 0f) { strike = true; blow = 0.42f; way = Mathf.Sign(d) * 0.2f; loose++; yield return null; } }
            }
            way = Mathf.Abs(want - me) < 0.4f ? 0f : Mathf.Sign(want - me);
            held = leaps && stands ? 0.3f : held - Time.deltaTime;
            jump = held > 0f;
            strike = false;
            blow -= Time.deltaTime;
            if (near < 4.4f && blow <= 0f && up < 2.5f) { strike = true; blow = 0.42f; if (Mathf.Abs(way) < 0.1f) way = side * 0.2f; }
            if (she.Health.CurrentHP < hers) { hits++; hers = she.Health.CurrentHP; }
            if (health.CurrentHP < hp) { Note($"HIT by {saw} for {hp - health.CurrentHP} at {Time.time - began:0.0} s, {near:0.0} apart, up {hero.position.y - 76f:0.0}, she {she.Doing}"); hp = health.CurrentHP; }
            if (Time.time - said > 5f) { said = Time.time; Note($"{Time.time - began:0} s, she {she.Health.CurrentHP} phase {she.Phase} {she.Doing} {clips.Now} at {x:0.0},{she.transform.position.y:0.0} he {me:0.0},{hero.position.y:0.0} hits {hits} kites struck at {loose}"); }
            yield return null;
        }
        way = 0f;
        jump = strike = false;
        Note(she == null || she.Health.IsDead ? $"SHE IS DOWN after {Time.time - began:0} s, he has {health.CurrentHP}, hits {hits}" : $"NOT WON: she {she.Health.CurrentHP}, he {health.CurrentHP}, {Time.time - began:0} s, hits {hits}");
    }

    // He knows what the hammers are for, and that this one comes to wherever he is: stands under one until it leaps, or a beak's length behind one while it walks, and goes.
    private static IEnumerator Woken(float most) {
        const float Late = 0.22f;
        Waker he = Object.FindFirstObjectByType<Waker>();
        if (he == null) { Note("nobody to fight"); yield break; }
        SpriteClips clips = he.GetComponentInChildren<SpriteClips>();
        Hammer[] hammers = Object.FindObjectsByType<Hammer>(FindObjectsSortMode.None).Where(h => h.transform.position.y > 42f).ToArray();
        string saw = "", now = "";
        float since = 0f, began = Time.time, blow = 0f, said = 0f, openTime = 0f, fled = 0f, runs = 1f;
        int hp = health.CurrentHP, first = hp, hits = 0, his = he.Health.CurrentHP, iron = he.Iron, rung = 0;
        while (he != null && !he.Health.IsDead && hero != null && health.CurrentHP > 0 && Time.time - began < most) {
            float x = he.transform.position.x, me = hero.position.x, apart = x - me, near = Mathf.Abs(apart), side = Mathf.Sign(apart), middle = 170.5f;
            if (clips.Now != saw) { saw = clips.Now; since = 0f; }
            since += Time.deltaTime;
            if (since > Late) now = saw;
            if (he.Iron < iron) { iron = he.Iron; Note($"{Time.time - began:0.0} s HAMMER, iron {iron}, he {he.Health.CurrentHP}, hero {health.CurrentHP}"); }
            bool stands = movement.LastOnGroundTime > 0f, down = now == "stagger", bare = iron == 0, open = down || bare && now is "lift" or "land" or "spit" or "gulp" or "crouch" or "idle" or "fill";
            if (down || bare) openTime += Time.deltaTime;
            Hammer mine = hammers.Where(h => !h.Sleeps).OrderBy(h => Mathf.Abs(h.transform.position.x - me)).FirstOrDefault();
            float want = x - side * 7f;
            bool leaps = false;
            if (!down && saw == "air") {
                // Away from where he stood when it left the floor.
                if (fled <= 0f) runs = me > middle ? -1f : 1f;
                fled = 0.9f;
            }
            fled -= Time.deltaTime;
            if (fled > 0f) want = me + runs * 7f;
            else if (down || bare && open) want = x - side * 3f;
            else if (now is "aim" or "peck") want = me - side * (near < 8f ? 4f : 0f);
            else if (!bare && mine != null) want = now == "crouch" ? mine.transform.position.x : mine.transform.position.x - side * 4.4f;
            if (saw == "step" && near < 7.5f && Mathf.Sign(side) == Mathf.Sign(me - x) * -1f) leaps = true;
            foreach (FloorFire f in Object.FindObjectsByType<FloorFire>(FindObjectsSortMode.None)) if (Mathf.Abs(f.transform.position.x - me) < 3.8f) leaps = true;
            foreach (Ember e in Object.FindObjectsByType<Ember>(FindObjectsSortMode.None)) {
                float d = e.transform.position.x - me;
                if (e.transform.position.y < 42.1f && Mathf.Abs(d) < 2.2f && Mathf.Sign(d) == Mathf.Sign(want - me)) leaps = true;
                if (e.transform.position.y > 42.1f && Mathf.Abs(d) < 1.6f && e.transform.position.y < hero.position.y + 6f) want = me - Mathf.Sign(d) * 3f;
            }
            foreach (Hammer h in hammers) {
                float d = me - h.transform.position.x;
                bool lit = h.transform.position.y > 60f && Mathf.Repeat(Beat.Now, 1f) > 0.1f && h.Warns;
                if (lit && Mathf.Abs(d) < 3.4f) want = h.transform.position.x + (d < 0f ? -4.4f : 4.4f);
            }
            way = Mathf.Abs(want - me) < 0.4f ? 0f : Mathf.Sign(want - me);
            jump = stands && leaps || !stands && hero.linearVelocity.y > 0f && jump;
            strike = false;
            blow -= Time.deltaTime;
            // Once at the start, like anybody would.
            bool tries = !bare && !down && rung == 0 && near < 5f;
            if ((open || tries) && near < 4.6f && blow <= 0f && he.transform.position.y < 44f) { strike = true; blow = 0.42f; if (tries) rung++; if (Mathf.Abs(way) < 0.1f) way = side * 0.2f; }
            if (he.Health.CurrentHP < his) { hits++; his = he.Health.CurrentHP; }
            if (health.CurrentHP < hp) { Note($"HIT by {saw} for {hp - health.CurrentHP} at {Time.time - began:0.0} s, {near:0.0} apart, he {he.Doing}"); hp = health.CurrentHP; }
            if (Time.time - said > 5f) { said = Time.time; Note($"{Time.time - began:0} s, he {he.Health.CurrentHP} iron {iron} {he.Doing} {clips.Now} at {x:0.0},{he.transform.position.y:0.0} hero {me:0.0} beat {60f / Beat.Seconds:0} hits {hits} open {openTime:0.0}"); }
            yield return null;
        }
        way = 0f;
        jump = strike = false;
        Note($"DUEL over after {Time.time - began:0.0} s, he {(he == null ? 0 : he.Health.CurrentHP)}, hero {health.CurrentHP} of {first}, {hits} hits, open {openTime:0.0} s, beat {60f / Beat.Seconds:0}");
    }

    // The First Gardener: he strikes until a seed falls, then keeps her off it: blows until she turns on him, away to the side where the plant is not, over the shears, and again.
    private static IEnumerator Garden(float most) {
        const float Late = 0.2f;
        FirstGardener she = Object.FindFirstObjectByType<FirstGardener>();
        if (she == null) { Note("nobody to fight"); yield break; }
        SpriteClips clips = she.GetComponentInChildren<SpriteClips>();
        string saw = "", now = "";
        float since = 0f, began = Time.time, blow = 0f, said = 0f, held = 0f;
        int hp = health.CurrentHP, blooms = 0, cut = 0;
        Sprout had = null;
        while (she != null && !she.Health.IsDead && hero != null && health.CurrentHP > 0 && Time.time - began < most) {
            string does = clips.Now;
            if (does != saw) { saw = does; since = 0f; }
            since += Time.deltaTime;
            if (since > Late) now = saw;
            float t = Time.time - began, me = hero.position.x, x = she.transform.position.x, apart = x - me, near = Mathf.Abs(apart), side = Mathf.Sign(apart);
            // He stays with the one he has chosen.
            Sprout plant = had != null && had.Grows ? had : Sprout.Nearest(me);
            if (plant != had) {
                if (had != null && had.Grown < 1f) { cut++; Note($"{t:0.0} s, CUT at {had.X:0.0}, it had {had.Grown:0.00}"); }
                if (plant != null) Note($"{t:0.0} s, a plant at {plant.X:0.0}, she {x:0.0}, he {me:0.0}");
                had = plant;
            }
            if (she.Blooms != blooms) { blooms = she.Blooms; Note($"{t:0.0} s, BLOOM {blooms}, she {she.Health.CurrentHP}, he {health.CurrentHP}"); }
            bool stands = movement.LastOnGroundTime > 0f, up = false, hit = false;
            float to = me;
            Bindweed weed = plant != null ? Bindweed.Nearest(plant.X, 2.6f) : null, prick = Bindweed.Nearest(me, 2.4f);
            bool angry = she.Angry || now is "tell" or "snip" && !she.Tending;
            if (weed != null && !(now is "tell" or "aim")) { to = weed.X + (me < weed.X ? -1.7f : 1.7f); hit = Mathf.Abs(weed.X - me) < 2.5f; }
            else if (angry || now == "aim") {
                // Where the plant is not. If that is a corner, over her.
                float off = plant != null ? (plant.X > x ? -1f : 1f) : -side;
                to = x + off * 8.5f;
                if (to < 131f || to > 163f) to = x - off * 8.5f;
            } else { to = x - side * 1.9f; hit = near < 3f; }
            if (prick != null && hit == false && Mathf.Abs(prick.X - me) < 2.4f) hit = true;
            up = saw == "snip" && near < 13f || saw == "tell" && since > 0.7f && near < 13f;
            // He passes her in the air.
            if (Mathf.Sign(to - x) != Mathf.Sign(me - x) && near < 4f && !(now is "aim" or "reach")) up = true;
            way = Mathf.Abs(to - me) < 0.4f ? 0f : Mathf.Sign(to - me);
            held = up && stands && held < -0.05f ? 0.4f : held - Time.deltaTime;
            jump = held > 0f;
            blow -= Time.deltaTime;
            strike = blow <= 0f && hit && saw != "snip";
            if (strike) { blow = 0.42f; if (Mathf.Abs(way) < 0.1f) way = (weed != null ? Mathf.Sign(weed.X - me) : side) * 0.2f; }
            if (health.CurrentHP < hp) Note($"HIT by {saw} for {hp - health.CurrentHP} at {t:0.0} s, he {me:0.0}, she {x:0.0}");
            hp = health.CurrentHP;
            if (t - said > 5f) { said = t; Note($"{t:0} s, she {she.Health.CurrentHP} part {she.Phase} {she.Doing} {clips.Now} at {x:0.0}, angry {she.Angry}, he {me:0.0} hp {hp}, plant {(plant != null ? plant.Grown : -1f):0.00}{(plant != null && plant.Choked ? " choked" : "")}"); }
            yield return null;
        }
        way = 0f;
        jump = strike = false;
        Note($"GARDEN over after {Time.time - began:0.0} s, she {(she == null ? 0 : she.Health.CurrentHP)}, he {health.CurrentHP}, {blooms} blooms, {cut} cut");
    }

    // Against any small creature: keeps two units away, strikes, and jumps when the warning is nearly over.
    // Against his other self. He sees everything a little late, like somebody who plays it for the second time.
    private static IEnumerator Mirrored(float most) {
        const float Late = 0.2f;
        OtherSelf it = null;
        float began = Time.time;
        while (it == null || !it.Fighting) { it = Object.FindFirstObjectByType<OtherSelf>(); if (Time.time - began > 12f) { Note("nobody to fight"); yield break; } yield return null; }
        SpriteClips clips = it.GetComponentInChildren<SpriteClips>();
        string saw = "", now = "";
        float since = 0f, blow = 0f, said = 0f, held = 0f;
        began = Time.time;
        int hp = health.CurrentHP, hits = 0, its = it.Health.CurrentHP, through = 0;
        bool under = Lake.Below;
        while (it != null && !it.Health.IsDead && hero != null && health.CurrentHP > 0 && Time.time - began < most) {
            float x = it.transform.position.x, me = hero.position.x, near = Mathf.Abs(x - me), side = Mathf.Sign(x - me);
            if (clips.Now != saw) { saw = clips.Now; since = 0f; }
            since += Time.deltaTime;
            if (since > Late) now = saw;
            if (Lake.Below != under) { under = Lake.Below; through++; }
            bool stands = movement.LastOnGroundTime > 0f, apart = it.Below != Lake.Below, open = now is "spent" or "stagger" or "land" or "fall", leaps = false, meets = saw is "tell" or "tell2" && near < 5.5f && it.Health.CurrentHP % 3 != 0;
            float want = me, gap = ThinIce.Here.Nearest(me), comes = it.ComesAt;
            if (!apart) {
                want = open || meets ? x - side * 1.7f : now is "tell" or "tell2" ? x - side * 8f : now == "hang" ? comes + (me > comes ? 5f : -5f) : now is "low" ? me : x - side * 5f;
                if (saw == "dash" && near < 8f || saw == "dive" && it.transform.position.y - hero.position.y < 6f) leaps = true;
            } else if (!float.IsNaN(comes)) want = comes + (me > comes ? 4.5f : -4.5f);
            else if (!float.IsNaN(gap) && Mathf.Abs(gap - me) < 12f) want = gap;
            foreach (IceWave wv in Object.FindObjectsByType<IceWave>(FindObjectsSortMode.None)) if (Mathf.Abs(wv.transform.position.x - me) < 3f && Mathf.Abs(wv.transform.position.y - hero.position.y) < 3f) leaps = true;
            foreach (Upthrust u in Object.FindObjectsByType<Upthrust>(FindObjectsSortMode.None)) if (Mathf.Abs(u.transform.position.x - me) < 2f) want = u.transform.position.x + (me > 192f ? -3.5f : 3.5f);
            want = Mathf.Clamp(want, 175.5f, 208.5f);
            // Not into a hole by mistake.
            if (!apart && stands && !float.IsNaN(gap) && Mathf.Abs(gap - me) < 4.2f && Mathf.Sign(gap - me) == Mathf.Sign(want - me) && Mathf.Abs(want - me) > 0.5f) leaps = true;
            way = Mathf.Abs(want - me) < 0.35f ? 0f : Mathf.Sign(want - me);
            held = leaps && stands ? 0.3f : held - Time.deltaTime;
            jump = held > 0f;
            strike = false;
            blow -= Time.deltaTime;
            // Into its blow, as somebody does who has heard it draw breath a few times. Now and then he strikes when he should not.
            bool dares = meets ? since > (saw == "tell" ? 0.36f : 0.2f) : open || now is "idle" or "run" && Random.value < 0.02f;
            if (!apart && dares && near < 2.9f && blow <= 0f && Mathf.Abs(it.transform.position.y + 0.8f - hero.position.y) < 1.8f) { strike = true; blow = 0.42f; way = side * 0.2f; }
            if (it.Health.CurrentHP < its) { hits++; its = it.Health.CurrentHP; }
            if (health.CurrentHP < hp) { Note($"HIT by {saw} for {hp - health.CurrentHP} at {Time.time - began:0.0} s, {near:0.0} apart, it {it.Doing}"); hp = health.CurrentHP; }
            if (Time.time - said > 5f) { said = Time.time; Note($"{Time.time - began:0} s, it {it.Health.CurrentHP} phase {it.Phase} {it.Doing} {clips.Now} at {x:0.0},{it.transform.position.y:0.0} he {me:0.0},{hero.position.y:0.0} hits {hits} hp {health.CurrentHP} through {through}"); }
            yield return null;
        }
        way = 0f;
        jump = strike = false;
        Note(it == null || it.Health.IsDead ? $"IT KNEELS after {Time.time - began:0} s, he has {health.CurrentHP}, hits {hits}, through {through}" : $"NOT WON: it {it.Health.CurrentHP}, he {health.CurrentHP}, {Time.time - began:0} s, hits {hits}, through {through}");
    }

    // Against the Swift, with one point of life. He sees a line a fifth of a second after it stands, runs out of it or jumps over it, and goes to where it ends.
    private static IEnumerator Swifted(float most, int tries) {
        for (int go = 1; go <= tries; go++) {
            Swift it = null;
            float began = Time.time;
            while (it == null || !it.Fighting) { it = Object.FindFirstObjectByType<Swift>(); way = 1f; if (Time.time - began > 14f) { way = 0f; Note("nobody to fight"); yield break; } yield return null; }
            began = Time.time;
            float said = 0f, blow = 0f, held = 0f, kept = 0f, keptAt = -9f;
            int part = 0, hits = 0, its = it.Health.CurrentHP;
            while (it != null && !it.Health.IsDead && hero != null && it.Fighting && Time.time - began < most) {
                Vector2 me = hero.position;
                float x = it.transform.position.x, want = x - Mathf.Sign(x - me.x) * 2f;
                SwiftLine[] all = Object.FindObjectsByType<SwiftLine>(FindObjectsSortMode.None);
                if (all.Length > 0 && !it.Open) want = me.x;
                want = Mathf.Clamp(want, it.LeftEnd + 0.8f, it.RightEnd - 0.8f);
                held -= Time.deltaTime;
                bool ground = movement.LastOnGroundTime > 0f && hero.linearVelocity.y < 1f, up = false;
                // Every step he could take now, and where it has him when each line comes down. The clearest one, and of those the nearest to where he wants to be.
                float top = -99f, go2 = 0f, still = 9f;
                for (int n = 0; n < 3; n++) for (int k = 0, d = n == 0 ? 0 : n == 1 ? -1 : 1; k < (d == 0 ? 1 : 14); k++) for (int h = 0; h < (ground ? 2 : 1); h++) {
                    float walk = d == 0 ? 0f : 0.04f + k * 0.06f, clear = 1.6f, x1 = 0f;
                    foreach (SwiftLine l in all) {
                        if (l.Cut || l.Age < 0.18f) continue;
                        Vector2 at = Ahead(me, hero.linearVelocity, d, walk, h == 1, held > 0f, Mathf.Max(0f, l.Due), it.LeftEnd + 0.4f, it.RightEnd - 0.4f, it.Ground);
                        clear = Mathf.Min(clear, SwiftLine.Off(at - Vector2.up * 0.45f, l.A, l.B), SwiftLine.Off(at + Vector2.up * 0.5f, l.A, l.B));
                    }
                    x1 = Mathf.Clamp(me.x + d * walk * 15f, it.LeftEnd + 0.4f, it.RightEnd - 0.4f);
                    if (d == 0 && h == 0) still = clear;
                    float worth = clear * 10f - Mathf.Abs(x1 - want) * 0.1f - h * 1.5f;
                    // Whoever changes his mind between two gaps is cut on the line between them.
                    if (d != 0 && d == kept && still < 1.1f && Time.time - keptAt < 0.35f) worth += 2.5f;
                    if (worth > top) { top = worth; go2 = d; up = h == 1; }
                }
                way = go2;
                if (go2 != 0f && (go2 == kept || Time.time - keptAt > 0.35f)) { kept = go2; keptAt = Time.time; }
                if (up) held = 0.24f;
                jump = held > 0f;
                strike = false;
                blow -= Time.deltaTime;
                if (it.Open && Mathf.Abs(x - me.x) < 2.8f && Mathf.Abs(it.transform.position.y - me.y) < 2.4f && blow <= 0f) { strike = true; blow = 0.36f; way = Mathf.Sign(x - me.x) * 0.2f; }
                if (it.Health.CurrentHP < its) { hits++; its = it.Health.CurrentHP; }
                if (it.Phase != part) { part = it.Phase; Note($"PART {part} at {Time.time - began:0.0} s, it {its}, hits {hits}"); }
                if (Time.time - said > 5f) { said = Time.time; Note($"{Time.time - began:0} s, it {its} part {it.Phase} {it.Doing} at {x:0.0},{it.transform.position.y:0.0} he {me.x:0.0},{me.y:0.0} lines {all.Length} hits {hits}"); }
                yield return null;
            }
            way = 0f;
            jump = strike = false;
            bool won = it == null || it.Health.IsDead;
            Note($"TRY {go}: {(won ? "THE SWIFT LANDS" : "he is cut")} after {Time.time - began:0.0} s, it {its}, part {part}, hits {hits}");
            if (won) yield break;
            // He wakes, and walks in again.
            began = Time.time;
            yield return new WaitForSeconds(0.3f);
        }
    }

    private static Vector2 Ahead(Vector2 at, Vector2 speed, int way, float walk, bool leaps, bool rising, float time, float left, float right, float ground) {
        const float Step = 0.02f;
        float vx = speed.x, vy = leaps ? 32f : speed.y;
        for (float t = 0f; t < time; t += Step) {
            float aim = t < walk ? way * 16f : 0f;
            vx = Mathf.MoveTowards(vx, aim, 130f * Step);
            vy = Mathf.Max(-20f, vy - 71f * Step);
            at += new Vector2(vx, vy) * Step;
            at.x = Mathf.Clamp(at.x, left, right);
            if (at.y < ground + 0.83f) { at.y = ground + 0.83f; vy = 0f; }
        }
        return at;
    }

    // Where a jump has him after that time: gravity and drag of the hero himself.
    private static float Comes(float y, float vy, float time) {
        for (float t = 0f; t < time; t += 0.01f) {
            float g = Mathf.Abs(vy) < 4f ? 30f : vy > 0f ? 50f + 1.1f * vy : 67f + 1.1f * vy;
            vy = Mathf.Max(-20f, vy - g * 0.01f);
            y += vy * 0.01f;
        }
        return y;
    }

    // Up the Swift's Road: from one pale patch to the next, always the lowest one he has not reached yet.
    private static IEnumerator Roaded(float most) {
        float began = Time.time, press = 0f, wait = 0f, highest = 0f, said = 0f;
        int falls = SwiftRoad.Here != null ? SwiftRoad.Here.Falls : 0, had = falls;
        // Side, low, high of every patch; side 0 is a ledge to stand on.
        float[][] holds = { new[] { 1f, 9f, 14f }, new[] { -1f, 14f, 18.5f }, new[] { 1f, 19.5f, 23.5f }, new[] { -1f, 25f, 29f }, new[] { 0f, 31.6f, 33.4f, 27f }, new[] { 1f, 37f, 41f }, new[] { -1f, 42.5f, 46f }, new[] { 1f, 48f, 51f }, new[] { -1f, 53.5f, 56.5f }, new[] { 0f, 60f, 61.4f, 31.5f } };
        int next = 0;
        bool anew = true;
        while (Time.time - began < most && hero != null && SwiftRoad.Here != null) {
            Vector2 me = hero.position;
            highest = Mathf.Max(highest, me.y);
            if (me.y > 60.4f && movement.LastOnGroundTime > 0f) { way = 0f; jump = false; Note($"UP THE ROAD in {Time.time - began:0.0} s, {SwiftRoad.Here.Falls - had} falls, clock {SwiftRoad.Here.Best:0.0}"); yield break; }
            // A patch is behind him when he has held on to it, not when he is higher than it.
            bool on = movement.LastOnGroundTime > 0f;
            if (anew || on) { next = System.Array.FindIndex(holds, h => me.y < h[1] + 0.9f); if (next < 0) next = holds.Length - 1; anew = false; }
            else if (holds[next][0] != 0f && next < holds.Length - 1 && (holds[next][0] > 0f ? me.x > 33.3f : me.x < 22.7f) && me.y > holds[next][1] + 0.3f && me.y < holds[next][2] + 0.5f) next++;
            float[] to = holds[next];
            float x = to[0] == 0f ? to[3] : to[0] > 0f ? 34f : 22f;
            bool wall = me.x < 22.6f || me.x > 33.4f, ground = movement.LastOnGroundTime > 0f;
            way = Mathf.Abs(x - me.x) < 0.3f ? 0f : Mathf.Sign(x - me.x);
            wait -= Time.deltaTime;
            press -= Time.deltaTime;
            // On something: off it at once. In the air: the second jump at the top of the first.
            float vy = hero.linearVelocity.y, t = Mathf.Max(0f, Mathf.Abs(x - me.x) - 0.4f) / 14f, comes = Comes(me.y, vy, t), more = Comes(me.y, vy * 0.2f + 25.8f, t);
            // In the air he works out how high he will be over there: too low, and he takes the second jump; too high, and he lets go for a moment.
            bool under = !ground && !wall && vy < 6f && comes < to[1] + 1.1f && (to[0] == 0f || more < to[2] - 0.5f || t < 0.2f);
            if (wait <= 0f && (ground || wall && vy < 14f || under)) { press = 0.38f; wait = 0.42f; }
            if (to[0] != 0f && !ground && !wall && comes > to[2] - 0.7f && Mathf.Abs(x - me.x) < 6f) way = 0f;
            jump = press > 0f;
            if (SwiftRoad.Here.Falls != falls) { falls = SwiftRoad.Here.Falls; Note($"falls {falls - had} at height {me.y:0.0}, going for {to[1]:0}, highest {highest:0.0}"); way = 0f; jump = false; press = 0f; wait = 0.3f; anew = true; }
            if (Time.time - said > 4f) { said = Time.time; Note($"{Time.time - began:0} s at {me.x:0.0},{me.y:0.0} for {to[1]:0}"); }
            yield return null;
        }
        way = 0f;
        jump = false;
        Note($"NOT UP: highest {highest:0.0}, {falls - had} falls");
    }

    // Stretch two: from ball to ball. He keeps above the next one, strikes down when it is close enough, and lets the blow carry him.
    private static IEnumerator Balls(float most) {
        float began = Time.time, press = 0f, wait = 0f, blow = 0f, highest = 0f;
        int had = SwiftRoad.Here.Falls, falls = had;
        var all = new System.Collections.Generic.List<SwiftThorn>();
        foreach (SwiftThorn t in Object.FindObjectsByType<SwiftThorn>(FindObjectsSortMode.None)) if (t.GetComponent<PogoTarget>() != null) all.Add(t);
        all.Sort((p, q) => p.transform.position.y.CompareTo(q.transform.position.y));
        int next = 0;
        float end = all[all.Count - 1].transform.position.y + 3.5f;
        while (Time.time - began < most && hero != null && SwiftRoad.Here != null) {
            Vector2 me = hero.position;
            highest = Mathf.Max(highest, me.y);
            bool ground = movement.LastOnGroundTime > 0f;
            if (ground && me.y > end) { way = 0f; jump = strike = false; rise = 0f; Note($"UP THE BALLS in {Time.time - began:0.0} s, {SwiftRoad.Here.Falls - had} falls"); yield break; }
            if (SwiftRoad.Here.Falls != falls) { falls = SwiftRoad.Here.Falls; Note($"falls {falls - had}, was at ball {next}, highest {highest:0.0}"); next = 0; press = 0f; wait = 0.3f; }
            if (ground) next = 0;
            float vy = hero.linearVelocity.y;
            Vector2 to = next < all.Count ? (Vector2)all[next].transform.position : new Vector2(32f, end + 1f);
            // Under a ball there is only its thorns: he goes up beside it, and over it when his feet are higher than it.
            float beside = me.x >= to.x ? 1f : -1f;
            if (to.x + beside * 2.4f > 32.6f || to.x + beside * 2.4f < 23.4f) beside = -beside;
            float aim = next < all.Count && me.y < to.y + 1.45f && !(vy < 0f && me.y > to.y + 1.1f) ? to.x + beside * 2.3f : to.x;
            way = Mathf.Abs(aim - me.x) < 0.25f ? 0f : Mathf.Sign(aim - me.x);
            wait -= Time.deltaTime;
            press -= Time.deltaTime;
            blow -= Time.deltaTime;
            // The second jump only when the first does not carry him over it, and never up into the one after.
            bool under = !ground && vy < 5f && me.y + (vy > 0f ? vy * vy / 110f : 0f) < to.y + 1.15f;
            if (wait <= 0f && (ground && Mathf.Abs(aim - me.x) < 0.6f || under)) { press = 0.42f; wait = 0.46f; }
            jump = press > 0f;
            strike = false;
            rise = 0f;
            float over = me.y - to.y;
            if (next < all.Count && !ground && vy < 0f && over > 0.8f && over < 2.9f && Mathf.Abs(to.x - me.x) < 1.1f) {
                rise = -1f;
                if (blow <= 0f) { strike = true; blow = 0.3f; }
            }
            if (next < all.Count && vy > 12f && blow > 0f && over > 0.4f) { next++; blow = 0f; wait = 0.18f; }
            yield return null;
        }
        way = rise = 0f;
        jump = strike = false;
        Note($"NOT UP THE BALLS: highest {highest:0.0}, {falls - had} falls");
    }

    // The King in his coat of wax. He keeps out of the sleeve, walks with the gap, puts out the thrown flame, and hunts the old bird.
    private static IEnumerator Crowned(float most) {
        WaxKing it = null;
        float began = Time.time;
        while (it == null || !it.Fighting) { it = Object.FindFirstObjectByType<WaxKing>(); if (Time.time - began > 12f) { Note("nobody to fight"); yield break; } yield return null; }
        SpriteClips clips = it.GetComponentInChildren<SpriteClips>();
        string saw = "", now = "";
        float since = 0f, blow = 0f, said = 0f, held = 0f;
        began = Time.time;
        int hp = health.CurrentHP, hits = 0, its = it.Health.CurrentHP, part = 0;
        while (it != null && !it.Health.IsDead && hero != null && health.CurrentHP > 0 && Time.time - began < most) {
            float x = it.transform.position.x, me = hero.position.x, near = Mathf.Abs(x - me), side = Mathf.Sign(x - me);
            if (clips.Now != saw) { saw = clips.Now; since = 0f; }
            since += Time.deltaTime;
            if (since > 0.2f) now = saw;
            if (it.Kneels) { way = 0f; jump = strike = false; Note($"HE KNEELS after {Time.time - began:0} s, he has {health.CurrentHP}, hits {hits}"); yield break; }
            if (it.Phase != part) { part = it.Phase; Note($"PART {part} at {Time.time - began:0.0} s, floor {it.transform.position.y:0.0}, he has {health.CurrentHP}"); }
            float reach = it.Phase == 3 ? 1.6f : 2.3f, want = x - side * reach;
            Transform aim = it.transform;
            if (now is "sweeptell") want = me - side * 6f;
            if (now is "throwtell" || now is "throw" && it.Phase < 3) want = me - side * 7f < 163f || me - side * 7f > 197f ? x + side * 6f : me - side * 7f;
            var lies = Object.FindFirstObjectByType<CrownFlame>();
            if (lies != null && lies.Lies && !lies.Out) { aim = lies.transform; want = aim.position.x - Mathf.Sign(aim.position.x - me) * 1.9f; }
            BoneFlame[] fire = Object.FindObjectsByType<BoneFlame>(FindObjectsSortMode.None);
            if (fire.Length > 0) {
                float best = 99f;
                for (float at = 163f; at < 197f; at += 0.4f) {
                    bool free = Mathf.Abs(at - x) > 2.2f || it.Phase == 3;
                    foreach (BoneFlame f in fire) if (Mathf.Abs(f.transform.position.x - at) < 1.35f) free = false;
                    if (free && Mathf.Abs(at - me) < best) { best = Mathf.Abs(at - me); want = at; }
                }
            }
            want = Mathf.Clamp(want, 162.8f, 197.2f);
            way = Mathf.Abs(want - me) < 0.3f ? 0f : Mathf.Sign(want - me);
            held = saw == "sweep" && near < 7f && movement.LastOnGroundTime > 0f ? 0.3f : held - Time.deltaTime;
            jump = held > 0f;
            strike = false;
            blow -= Time.deltaTime;
            float to = aim.position.x - me;
            if (Mathf.Abs(to) < reach + 0.5f && blow <= 0f && now != "sweeptell" && movement.LastOnGroundTime > 0f) { strike = true; blow = 0.42f; way = Mathf.Sign(to) * 0.2f; }
            if (it.Health.CurrentHP < its) { hits++; its = it.Health.CurrentHP; }
            if (health.CurrentHP < hp) Note($"HIT by {saw} for {hp - health.CurrentHP} at {Time.time - began:0.0} s, {near:0.0} apart, it {it.Doing}, fires {fire.Length}");
            hp = health.CurrentHP;
            if (Time.time - said > 5f) { said = Time.time; Note($"{Time.time - began:0} s, it {it.Health.CurrentHP} phase {it.Phase} {it.Doing} {clips.Now} at {x:0.0},{it.transform.position.y:0.0} he {me:0.0},{hero.position.y:0.0} hits {hits} hp {health.CurrentHP}"); }
            yield return null;
        }
        way = 0f;
        jump = strike = false;
        Note(it == null || it.Health.IsDead ? $"THE KING FALLS after {Time.time - began:0} s, he has {health.CurrentHP}, hits {hits}" : $"NOT WON: it {it.Health.CurrentHP}, he {health.CurrentHP}, {Time.time - began:0} s, hits {hits}");
    }

    private static IEnumerator Slay(float seconds) {
        EnemyHealth foe = null;
        float near = 30f;
        foreach (EnemyHealth e in Object.FindObjectsByType<EnemyHealth>(FindObjectsSortMode.None)) {
            float d = Vector2.Distance(e.transform.position, hero.position);
            if (d < near) { near = d; foe = e; }
        }
        if (foe == null) { Note("NOBODY"); yield break; }
        var clips = foe.GetComponent<SpriteClips>();
        float told = 0f, start = Time.time;
        while (foe != null && foe.gameObject.activeInHierarchy && Time.time < start + seconds) {
            float gap = foe.transform.position.x - hero.position.x, side = Mathf.Sign(gap);
            string now = clips != null ? clips.Now : "";
            told = now.StartsWith("tell") ? told + Time.deltaTime : 0f;
            if (told > 0.6f) { jump = true; way = side; yield return new WaitForSeconds(0.45f); jump = false; way = 0f; told = 0f; continue; }
            way = Mathf.Abs(gap) > 2f ? side : 0f;
            if (Mathf.Abs(gap) < 2.2f) { way = side; yield return null; way = 0f; strike = true; yield return null; yield return null; strike = false; yield return new WaitForSeconds(0.25f); }
            yield return null;
        }
        way = 0f;
        jump = strike = false;
        Note(foe == null || !foe.gameObject.activeInHierarchy ? $"SLAIN in {Time.time - start:0.0} s" : "STILL ALIVE");
    }

    // Against the Librarian: he goes for the letter that is nearest, and gets out of the way of what he has seen for a fifth of a second.
    private static IEnumerator Written(float most) {
        const float Late = 0.2f;
        Librarian she = Object.FindFirstObjectByType<Librarian>();
        if (she == null) { Note("nobody to fight"); yield break; }
        float began = Time.time, blow = 0f, said = 0f, held = 0f, floor = GameObject.Find("The empty page") != null ? she.transform.position.y : hero.position.y - 0.85f, sawPeck = 0f, sawThorns = 0f;
        int hp = health.CurrentHP, letters = -1;
        string word = "-";
        while (she != null && !she.Health.IsDead && hero != null && health.CurrentHP > 0 && Time.time - began < most) {
            float t = Time.time - began, feet = hero.position.y - 0.85f, to = hero.position.x, near = 99f, me = to;
            bool stands = movement.LastOnGroundTime > 0f, up = false, hit = false;
            RedLetter best = null;
            int left = 0;
            foreach (RedLetter l in she.Letters) { left++; float d = Mathf.Abs(l.Middle.x - me); if (d < near) { near = d; best = l; } }
            if (she.Reads != word || left != letters) { word = she.Reads; letters = left; Note($"{t:0.0} s, word {word}, letters {left}, she {she.Health.CurrentHP}, he {me:0.0},{feet - floor:0.0} hp {hp}"); }
            Vector2 goal = best != null ? best.Middle : she.Stop.gameObject.activeSelf ? she.Stop.transform.position : new Vector2(float.NaN, 0f);
            if (!float.IsNaN(goal.x)) {
                // With the wind at work the left end is full of thorns: nobody stands on that side of a letter there.
                float side = me < goal.x && !(word is "WIND" or "BOTH" && goal.x < 19f) ? -1f : 1f;
                to = goal.x + side * 1.5f;
                float high = goal.y - hero.position.y;
                hit = Mathf.Abs(goal.x - me) < 2.6f && Mathf.Abs(high) < 2.2f;
                up = high > 1.6f && Mathf.Abs(goal.x - me) < 3.5f;
            }
            // What falls: the marks. He does not stop under one.
            foreach (InkQuill q in Object.FindObjectsByType<InkQuill>(FindObjectsSortMode.None)) {
                Vector2 at = q.transform.position;
                bool flies = Mathf.Abs(at.y - floor) < 7f && at.y < floor + 8f;
                if (flies) { float d = Mathf.Abs(at.x - me); if (d < 5f && Mathf.Abs(at.y - feet - 0.8f) < 1.5f) up = true; }
                else if (Mathf.Abs(at.x - me) < 0.95f) to = me + (me >= at.x ? 1f : -1f) * 2f;
            }
            sawThorns = she.Grows.y > she.Grows.x && me > she.Grows.x - 0.6f && me < she.Grows.y + 0.6f ? sawThorns + Time.deltaTime : 0f;
            if (sawThorns > Late && feet < floor + 1.6f) {
                // Out at the nearer end, or up.
                float a = she.Grows.x - 1.5f, b = she.Grows.y + 1.5f;
                to = me - a < b - me && a > 13.5f || b > 53f ? a : b;
                up = sawThorns > 0.75f;
            }
            sawPeck = float.IsNaN(she.Pecks) ? 0f : sawPeck + Time.deltaTime;
            if (sawPeck > Late && Mathf.Abs(she.Pecks - me) < 3f) to = she.Pecks + (me >= she.Pecks && she.Pecks < 50f ? 4.5f : -4.5f);
            way = Mathf.Abs(to - me) < 0.35f ? 0f : Mathf.Sign(to - me);
            // A blow swallows a press: he lets go of the key and presses it again, as a person does.
            held = up && stands && held < -0.05f ? 0.4f : held - Time.deltaTime;
            jump = held > 0f;
            blow -= Time.deltaTime;
            strike = blow <= 0f && hit;
            if (strike) { blow = 0.42f; if (!float.IsNaN(goal.x)) way = Mathf.Sign(goal.x - me) * 0.3f; }
            if (health.CurrentHP < hp) Note($"HIT for {hp - health.CurrentHP} at {t:0.0} s in {word}, he {me:0.0},{feet - floor:0.0}");
            hp = health.CurrentHP;
            if (t - said > 5f) { said = t; Note($"{t:0} s, {word} {left}, he {me:0.0},{feet - floor:0.0} hp {hp}, goal {goal.x:0.0}"); }
            yield return null;
        }
        way = 0f;
        jump = strike = false;
        Note($"PAGE over after {Time.time - began:0.0} s, she {(she == null ? 0 : she.Health.CurrentHP)}, he {health.CurrentHP}");
    }

    // The four letters: he goes for the nearest one and jumps when they come at him along the ground or out of it.
    private static IEnumerator Spelled(float seconds) {
        int hp = health.CurrentHP, had = -1;
        string read = "";
        for (float t = 0f, blow = 0f; t < seconds && hero != null; t += Time.deltaTime) {
            Letter foe = null;
            float near = 30f;
            int left = 0;
            var row = new List<Letter>();
            foreach (Letter l in Object.FindObjectsByType<Letter>(FindObjectsSortMode.None)) {
                if (!l.Alive || Mathf.Abs(l.transform.position.y - hero.position.y) > 6f) continue;
                left++;
                row.Add(l);
                float d = Mathf.Abs(l.transform.position.x - hero.position.x);
                if (d < near) { near = d; foe = l; }
            }
            if (left != had) { had = left; Note($"{t:0.0} s, letters left {left}"); }
            if (foe == null) break;
            row.Sort((a, b) => a.transform.position.x.CompareTo(b.transform.position.x));
            string word = string.Concat(row.ConvertAll(l => l.sign.ToString()));
            if (word != read) { read = word; Note($"{t:0.0} s, reads {word}"); }
            float side = Mathf.Sign(foe.transform.position.x - hero.position.x);
            way = near > 1.8f ? side : 0f;
            jump = foe.GetComponentInChildren<EnemyHitbox>() != null && near < 3.4f && near > 1.6f || hero.linearVelocity.y > 1f && jump;
            blow -= Time.deltaTime;
            strike = blow <= 0f && near < 2.2f && foe.Look.enabled;
            if (strike) { blow = 0.42f; if (way == 0f) way = side * 0.2f; }
            if (health.CurrentHP != hp) { Note($"HIT {hp - health.CurrentHP} at {t:0.0} s"); hp = health.CurrentHP; }
            yield return null;
        }
        way = 0f;
        jump = strike = false;
        Note("LETTERS over");
    }

    // Up between two walls: jumps, holds towards the far one until it stops him, jumps off it, and so on.
    private static IEnumerator Climb(float y) {
        if (way == 0f) way = 1f;
        for (float end = Time.time + 14f; hero.position.y < y && Time.time < end;) {
            jump = true;
            yield return new WaitForSeconds(0.28f);
            jump = false;
            for (float t = 0f; t < 0.7f && Mathf.Abs(hero.linearVelocity.x) > 0.2f; t += Time.deltaTime) yield return null;
            yield return new WaitForSeconds(0.05f);
            way = -way;
        }
        way = 0f;
    }

    // Off the edge with the button held: wings open, and he steers for x until he stands again.
    // Over to the wind if it is named, then up on open wings until he is in another place and so high, then over to x.
    private static IEnumerator Soar(string scene, float high, float x, float wind) {
        Find();
        jump = true;
        float began = Time.time, slowest = 99f, came = -1f;
        while (Time.time - began < 16f) {
            if (hero == null) { Find(); yield return null; continue; }
            bool there = SceneManager.GetActiveScene().name == scene;
            if (!float.IsNaN(wind)) way = Mathf.Abs(wind - hero.position.x) < 0.5f ? 0f : Mathf.Sign(wind - hero.position.x);
            if (there && came < 0f) { came = Time.time - began; Note($"CAME UP after {came:0.0}s at {hero.position.x:0.0},{hero.position.y:0.0} rising {hero.linearVelocity.y:0}"); }
            if (Time.time - began > 1f && (!there || hero.position.y < high)) slowest = Mathf.Min(slowest, hero.linearVelocity.y);
            if (there && hero.position.y > high) break;
            yield return null;
        }
        while (Time.time - began < 24f && hero != null && movement.LastOnGroundTime <= 0f) { way = Mathf.Abs(x - hero.position.x) < 0.5f ? 0f : Mathf.Sign(x - hero.position.x); yield return null; }
        jump = false;
        way = 0f;
        Note($"SOARED in {Time.time - began:0.0}s, slowest he rose {slowest:0.0}");
    }

    private static IEnumerator Fly(float x) {
        Find();
        float top = hero.position.y, began = Time.time, blown = 0f, side = Mathf.Sign(x - hero.position.x), fastest = 0f;
        Vector2 from = hero.position;
        Glide wings = hero.GetComponent<Glide>();
        jump = true;
        while (hero != null && Time.time - began < 14f && !(Time.time - began > 0.4f && movement.LastOnGroundTime > 0f)) {
            way = Mathf.Abs(x - hero.position.x) < 0.5f ? 0f : Mathf.Sign(x - hero.position.x);
            top = Mathf.Max(top, hero.position.y);
            fastest = Mathf.Max(fastest, hero.linearVelocity.magnitude);
            if (wings.Gliding && wings.InWind) blown += Time.deltaTime;
            yield return null;
        }
        jump = false;
        way = 0f;
        Note($"FLEW from {from.x:0.0},{from.y:0.0} top {top:0.0} in {Time.time - began:0.0}s, {blown:0.0}s in the wind, fastest {fastest:0}");
        yield return new WaitForSeconds(0.2f);
    }

    private static IEnumerator Land() {
        for (float t = 0f; t < 9f && (!Find() || movement.LastOnGroundTime <= 0f); t += Time.deltaTime) yield return null;
    }

    private static void Begin() {
        if (Time.captureFramerate == Rate) return;
        frame = 0;
        Time.captureFramerate = Rate;
        GameManager.Instance.StartCoroutine(Shoot());
    }

    private static void End() {
        Time.captureFramerate = 0;
        watching = false;
        stills = null;
        film?.Dispose();
        film = null;
        if (heard == null) return;
        AudioRenderer.Stop();
        AudioListener.volume = 0.03f;
        heard.Dispose();
        heard = null;
    }

    private static void Hear() {
        int n = AudioRenderer.GetSampleCountForCaptureFrame() * (AudioSettings.speakerMode == AudioSpeakerMode.Mono ? 1 : 2);
        using var wave = new Unity.Collections.NativeArray<float>(n, Unity.Collections.Allocator.Temp);
        AudioRenderer.Render(wave);
        var bytes = new byte[n * 2];
        for (int i = 0; i < n; i++) {
            short s = (short)(Mathf.Clamp(wave[i], -1f, 1f) * 32767f);
            bytes[i * 2] = (byte)s;
            bytes[i * 2 + 1] = (byte)(s >> 8);
        }
        heard.Write(bytes, 0, bytes.Length);
    }

    private static IEnumerator Shoot() {
        var small = new Texture2D(Wide, High, TextureFormat.RGBA32, false);
        var to = new Color32[Wide * High];
        while (Time.captureFramerate == Rate) {
            yield return new WaitForEndOfFrame();
            if (Time.captureFramerate != Rate) break;
            bool still = stills != null && frame % StillEvery == 0;
            if (film != null || still) {
                Texture2D t = ScreenCapture.CaptureScreenshotAsTexture();
                Color32[] from = t.GetPixels32();
                for (int y = 0; y < High; y++) {
                    int row = y * t.height / High * t.width;
                    for (int x = 0; x < Wide; x++) to[y * Wide + x] = from[row + x * t.width / Wide];
                }
                Object.Destroy(t);
                small.SetPixels32(to);
                small.Apply();
                film?.AddFrame(small);
                if (heard != null) Hear();
                if (still) File.WriteAllBytes($"{stills}/{frame / StillEvery:000}.png", small.EncodeToPNG());
            }
            frame++;
        }
        Object.Destroy(small);
    }

    // Real time, frame by frame: does the picture jump, does it stand still?
    private static IEnumerator Watch(string file) {
        float last = Time.realtimeSinceStartup;
        while (watching) {
            yield return new WaitForEndOfFrame();
            if (!Find()) continue;
            float now = Time.realtimeSinceStartup;
            Vector2 on = (Vector2)(hero.transform.position - eye.transform.position);
            notes.AppendLine($"{SceneManager.GetActiveScene().name} {(now - last) * 1000f:0} ms at {hero.transform.position.x:0.00},{hero.transform.position.y:0.00} speed {hero.linearVelocity.y:0.0} screen {on.x:0.00},{on.y:0.00}");
            last = now;
        }
        File.WriteAllText(file, notes.ToString());
    }
}
