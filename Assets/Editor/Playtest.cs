using System.Collections.Generic;
using System.Globalization;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Walks the player through a route with scripted key presses and reports what went wrong, so a
// level can be proved passable without a person playing it. Uses save slot 3 only.
// A route is "x,floor,mode,extra; ...":
//   at    start here (teleport)          walk  just walk (or fall)
//   jump  jump when the goal is higher   feed  stand here and feed the lamp
//   over  stand at x = extra, go up (jump or spore cap), then steer over to x
//   leap  jump from here onto the cap at x = extra, ride it up, then steer over to x
//   n     jump when passing x = n; extra = seconds until a dash (0 = none)
public static class Playtest {
    public static string Report = "";
    private static bool begun;

    public static void Begin() {
        EditorSceneManager.OpenScene("Assets/Scenes/MainMenu.unity");
        begun = false;
        // Or it stands still as soon as another window is in front. Route.Restore takes it back when play mode ends.
        PlayerSettings.runInBackground = true;
        EditorApplication.isPlaying = true;
    }

    // Pictures of the game as the player sees it, one per spot, into Temp/shots.
    public static void Shoot(string spots) {
        System.IO.Directory.CreateDirectory("Temp/shots");
        PlayerInput.Autoplay = () => new PlayerInput.Scripted();
        var body = GameObject.FindGameObjectWithTag("Player").GetComponent<Rigidbody2D>();
        string[] list = spots.Split(';');
        int i = 0; float next = Time.time;
        bool placed = false;
        void Tick() {
            if (!EditorApplication.isPlaying || i >= list.Length) { EditorApplication.update -= Tick; return; }
            if (Time.time < next) return;
            string[] p = list[i].Trim().Split(',');
            if (!placed) { body.position = new Vector2(float.Parse(p[1], CultureInfo.InvariantCulture), float.Parse(p[2], CultureInfo.InvariantCulture) + 1.3f); body.linearVelocity = Vector2.zero; placed = true; next = Time.time + 2f; return; }
            ScreenCapture.CaptureScreenshot($"Temp/shots/{p[0]}.png");
            placed = false; i++; next = Time.time + 0.3f;
        }
        EditorApplication.update += Tick;
    }

    // One look at every region as it is played, into Temp/tour: where he comes in, at two hearths and beside two enemies.
    // share: how much life he has, because the light changes with it. Silent, slot 3. Ends "[TOUR] done".
    public static void Tour(string scenes = "Emberfall,Town,Glass,Mire,CinderWorks,Spires,DimArchive,MirrorLake,Ascent,Shop,Finish", float share = 1f) {
        Application.runInBackground = true;
        AudioListener.volume = 0f;
        System.IO.Directory.CreateDirectory("Temp/tour");
        GameManager.Instance.StartCoroutine(TourRoutine(scenes.Split(','), share));
    }

    private static void Live(GameObject player, float share) {
        var health = player.GetComponent<PlayerHealth>();
        var saved = new SerializedObject(health);
        saved.FindProperty("hp").intValue = Mathf.Max(1, Mathf.RoundToInt(health.MaxHP * share));
        saved.ApplyModifiedPropertiesWithoutUndo();
    }

    private static System.Collections.IEnumerator TourRoutine(string[] scenes, float share) {
        if (!begun) { begun = true; GameManager.Instance.LoadProfile(2); yield return new WaitForSecondsRealtime(5f); }
        PlayerInput.Autoplay = () => new PlayerInput.Scripted();
        foreach (string scene in scenes) {
            GameManager.Instance.GoToScene(scene, "");
            yield return new WaitForSecondsRealtime(5f);
            GameObject player = GameObject.FindGameObjectWithTag("Player");
            if (player == null) continue;
            var spots = new List<Vector3> { player.transform.position };
            foreach (CheckPoint c in Object.FindObjectsByType<CheckPoint>(FindObjectsSortMode.InstanceID)) if (spots.Count < 3) spots.Add(c.transform.position + Vector3.up);
            EnemyHealth[] foes = Object.FindObjectsByType<EnemyHealth>(FindObjectsSortMode.InstanceID);
            for (int i = 0; i < foes.Length && spots.Count < 5; i += Mathf.Max(1, foes.Length / 2)) spots.Add(foes[i].transform.position + new Vector3(-4f, 1f, 0f));
            for (int i = 0; i < spots.Count; i++) {
                // Whoever fell in the last place is somebody new in this one.
                player = GameObject.FindGameObjectWithTag("Player");
                if (player == null) { yield return new WaitForSecondsRealtime(4f); player = GameObject.FindGameObjectWithTag("Player"); }
                if (player == null) break;
                Live(player, 1f);
                var body = player.GetComponent<Rigidbody2D>();
                body.position = spots[i];
                body.linearVelocity = Vector2.zero;
                yield return new WaitForSecondsRealtime(1.4f);
                if (player == null) continue;
                Live(player, share);
                yield return new WaitForSecondsRealtime(0.5f);
                ScreenCapture.CaptureScreenshot($"Temp/tour/{scene}_{i}.png");
                yield return new WaitForSecondsRealtime(0.3f);
            }
        }
        Debug.Log("[TOUR] done");
    }

    // Call again until it says ready: each call does the next step.
    public static string Enter(string scene, string entrance) {
        if (!EditorApplication.isPlaying) return "not playing yet";
        Application.runInBackground = true;
        if (!begun) { begun = true; GameManager.Instance.LoadProfile(2); return "loading slot 3"; }
        if (UnityEngine.SceneManagement.SceneManager.GetActiveScene().name != scene) { GameManager.Instance.GoToScene(scene, entrance); return "going to " + scene; }
        return "ready";
    }

    // Stands on every moving platform of the scene with nothing pressed, then jumps straight up on it.
    // "[RIDE] name: moved=.. drift=.. on=.. jump=.."; ends "[WALK] ride done".
    public static void Ride(float seconds = 7f) {
        PlayerInput.Autoplay = () => new PlayerInput.Scripted();
        GameObject.FindGameObjectWithTag("Player").GetComponent<PlayerMovement>().StartCoroutine(RideRoutine(seconds));
    }

    private static System.Collections.IEnumerator RideRoutine(float seconds) {
        foreach (EnemyHealth e in Object.FindObjectsByType<EnemyHealth>(FindObjectsSortMode.None)) e.gameObject.SetActive(false);
        var body = GameObject.FindGameObjectWithTag("Player").GetComponent<Rigidbody2D>();
        var feet = body.GetComponent<BoxCollider2D>();
        foreach (MovingPlatform slab in Object.FindObjectsByType<MovingPlatform>(FindObjectsSortMode.InstanceID)) {
            Collider2D top = slab.GetComponent<Collider2D>();
            body.position = new Vector2(top.bounds.center.x, top.bounds.max.y + 1.4f);
            body.linearVelocity = Vector2.zero;
            yield return new WaitForSeconds(0.6f);
            float start = body.position.x - slab.transform.position.x, drift = 0f, low = 9999f, high = -9999f, lowY = 9999f, highY = -9999f;
            int off = 0, steps = 0;
            for (float t = 0f; t < seconds; t += Time.fixedDeltaTime) {
                yield return new WaitForFixedUpdate();
                Vector2 at = slab.GetComponent<Rigidbody2D>().position;
                low = Mathf.Min(low, at.x); high = Mathf.Max(high, at.x); lowY = Mathf.Min(lowY, at.y); highY = Mathf.Max(highY, at.y);
                drift = Mathf.Max(drift, Mathf.Abs(body.position.x - at.x - start));
                steps++;
                if (Mathf.Abs(feet.bounds.min.y - top.bounds.max.y) > 0.25f) off++;
            }
            PlayerInput.Autoplay = () => new PlayerInput.Scripted { jump = true };
            yield return null;
            yield return new WaitForSeconds(0.5f);
            yield return new WaitForSeconds(1.1f);
            PlayerInput.Autoplay = () => new PlayerInput.Scripted();
            bool back = Mathf.Abs(feet.bounds.min.y - top.bounds.max.y) < 0.3f;
            Debug.Log($"[RIDE] {slab.transform.parent?.name} {(Vector2)slab.transform.position}: moved={high - low:0.0}x{highY - lowY:0.0} drift={drift:0.00} off={off}/{steps} jump={(back ? "landed on it" : "MISSED")}");
        }
        Debug.Log("[WALK] ride done");
    }

    // Stands beside one enemy of each name and takes what it gives. For every blow: how far its picture
    // was from the player at that moment, and a photograph. "[BLOW] ..."; ends "[WALK] blows done".
    public static void Blows(string names, float seconds = 6f) {
        PlayerInput.Autoplay = () => new PlayerInput.Scripted();
        GameObject.FindGameObjectWithTag("Player").GetComponent<PlayerMovement>().StartCoroutine(BlowsRoutine(names, seconds));
    }

    private static System.Collections.IEnumerator BlowsRoutine(string names, float seconds) {
        var body = GameObject.FindGameObjectWithTag("Player").GetComponent<Rigidbody2D>();
        var health = body.GetComponent<PlayerHealth>();
        var skin = body.GetComponent<BoxCollider2D>();
        foreach (string name in names.Split(' ')) {
            EnemyHealth foe = null;
            foreach (EnemyHealth e in Object.FindObjectsByType<EnemyHealth>(FindObjectsSortMode.InstanceID)) if (e.name.StartsWith(name) || e.transform.root.name.StartsWith(name)) { foe = e; break; }
            if (foe == null) { Debug.Log($"[BLOW] no {name} here"); continue; }
            SpriteRenderer picture = foe.GetComponentInChildren<SpriteRenderer>();
            health.Heal(500);
            body.position = new Vector2(foe.transform.position.x + 3.5f, foe.transform.position.y + (name == "Pegion" ? -4f : 0.5f));
            body.linearVelocity = Vector2.zero;
            int last = health.CurrentHP, blows = 0;
            float lastBlow = -9f;
            for (float t = 0f; t < seconds && foe != null; t += Time.deltaTime) {
                yield return null;
                if (health.CurrentHP < last) {
                    Bounds a = skin.bounds, b = picture.bounds;
                    float gx = Mathf.Max(0f, Mathf.Max(a.min.x - b.max.x, b.min.x - a.max.x)), gy = Mathf.Max(0f, Mathf.Max(a.min.y - b.max.y, b.min.y - a.max.y));
                    Debug.Log($"[BLOW] {name} {t:0.00}s took {last - health.CurrentHP}, picture away {gx:0.00},{gy:0.00}, since the last {(lastBlow < 0f ? "-" : (t - lastBlow).ToString("0.00"))}, doing {foe.GetComponentInChildren<EnemyState>()?.CurrentState}, sprite {picture.sprite.name}");
                    if (blows++ < 2) ScreenCapture.CaptureScreenshot($"Temp/shots/blow_{name}_{blows}.png");
                    lastBlow = t;
                    if (health.CurrentHP < 60) health.Heal(500);
                }
                last = health.CurrentHP;
            }
        }
        Debug.Log("[WALK] blows done");
    }

    // Swings each weapon for three seconds at four targets that never move or die, at full health
    // and near death, and logs what each target lost: "[SPAR] weapon health: 2u=.. 4u=.. 6u=.. 9u=..".
    // Ids separated by spaces; "ember-blade" is the starting blade.
    public static void Spar(string weapons, float x, float floor) {
        GameRunProfile run = GameManager.Instance.activeRun;
        GameObject player = GameObject.FindGameObjectWithTag("Player");
        var body = player.GetComponent<Rigidbody2D>();
        var health = player.GetComponent<PlayerHealth>();
        float[] away = { 2f, 4f, 6f, 9f };
        var dummies = new List<EnemyHealth>();
        foreach (EnemyHealth e in Object.FindObjectsByType<EnemyHealth>(FindObjectsInactive.Include, FindObjectsSortMode.InstanceID)) {
            if (dummies.Count == away.Length) { e.gameObject.SetActive(false); continue; }
            e.gameObject.SetActive(true);
            foreach (MonoBehaviour m in e.GetComponentsInChildren<MonoBehaviour>()) if (m != e && m is not EnemyState) m.enabled = false;
            e.GetComponent<Rigidbody2D>().bodyType = RigidbodyType2D.Static;
            var so = new SerializedObject(e);
            so.FindProperty("knockbackable").boolValue = false;
            so.ApplyModifiedPropertiesWithoutUndo();
            e.transform.position = new Vector3(x + away[dummies.Count], floor + 1.2f, 0f);
            dummies.Add(e);
        }

        Tame();
        var rounds = new List<(string id, bool low)>();
        foreach (string id in weapons.Split(' ')) { rounds.Add((id, false)); rounds.Add((id, true)); }
        int r = -1, swings = 0;
        float until = 0f;
        player.GetComponent<PlayerCombat>().Swung += _ => swings++;
        // Sixty even frames a second of game time, however slowly the editor really runs.
        Time.captureFramerate = 60;
        void Tick() {
            if (!EditorApplication.isPlaying || body == null) { Time.captureFramerate = 0; EditorApplication.update -= Tick; return; }
            body.position = new Vector2(x, floor + 1.19f);
            body.linearVelocity = Vector2.zero;
            // Touching a target still hurts; the tier under test must hold.
            if (r >= 0 && rounds[r].low && health.CurrentHP < health.MaxHP / 5) health.Heal(health.MaxHP / 5 - health.CurrentHP);
            if (Time.time < until) return;
            if (r >= 0) {
                string line = $"[SPAR] {rounds[r].id} {(rounds[r].low ? "ember " : "steady")}: swings={swings}";
                for (int i = 0; i < dummies.Count; i++) line += $" {away[i]}u={100000 - Hp(dummies[i], -1)}";
                Debug.Log(line);
            }
            if (++r >= rounds.Count) { EditorApplication.update -= Tick; PlayerInput.Autoplay = null; run.equippedWeapon = null; Time.captureFramerate = 0; Debug.Log("[SPAR] done"); return; }
            Weapon w = GameManager.Instance.Assets.FindGood<Weapon>(rounds[r].id);
            run.equippedWeapon = rounds[r].id == Weapon.BladeId ? null : w;
            health.Heal(9999);
            if (rounds[r].low) health.Drain(Mathf.RoundToInt(health.MaxHP * 0.8f));
            foreach (EnemyHealth d in dummies) Hp(d, 100000);
            until = Time.time + 3f;
            swings = 0;
        }
        PlayerInput.Autoplay = () => new PlayerInput.Scripted { attack = Time.frameCount % 2 == 0 };
        player.GetComponent<PlayerState>().IsFacingRight = true;
        EditorApplication.update += Tick;
    }

    // Pictures of the open scene without playing it: "name x y, name x y". Temp/shots/<name>.png.
    public static void Photo(string spots, float half = 13.5f) {
        System.IO.Directory.CreateDirectory("Temp/shots");
        var eye = new GameObject("Photo camera").AddComponent<Camera>();
        eye.orthographic = true;
        eye.orthographicSize = half;
        eye.clearFlags = CameraClearFlags.SolidColor;
        eye.backgroundColor = Color.black;
        eye.targetTexture = new RenderTexture(1280, 720, 24);
        foreach (string spot in spots.Split(',')) {
            string[] p = spot.Trim().Split(' ');
            var c = System.Globalization.CultureInfo.InvariantCulture;
            eye.transform.position = new Vector3(float.Parse(p[1], c), float.Parse(p[2], c), -10f);
            eye.Render();
            RenderTexture.active = eye.targetTexture;
            var tex = new Texture2D(1280, 720);
            tex.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0);
            tex.Apply();
            RenderTexture.active = null;
            System.IO.File.WriteAllBytes($"Temp/shots/{p[0]}.png", tex.EncodeToPNG());
            Object.DestroyImmediate(tex);
        }
        Object.DestroyImmediate(eye.gameObject);
    }

    // Close pictures of each weapon carried, at full swing and near death: Temp/shots/arm_<id>_<n>.png.
    public static void Arms(string weapons, float x, float floor) {
        GameRunProfile run = GameManager.Instance.activeRun;
        var player = GameObject.FindGameObjectWithTag("Player");
        var body = player.GetComponent<Rigidbody2D>();
        var health = player.GetComponent<PlayerHealth>();
        string[] ids = weapons.Split(' ');
        var eye = new GameObject("Close camera").AddComponent<Camera>();
        foreach (Camera c in Camera.allCameras) if (c != eye) { eye.CopyFrom(c); break; }
        eye.orthographic = true;
        eye.orthographicSize = 4.5f;
        eye.targetTexture = new RenderTexture(640, 400, 24);
        eye.enabled = false;
        System.IO.Directory.CreateDirectory("Temp/shots");
        Time.captureFramerate = 60;
        int i = -1, frame = 0;
        void Shot(int n) {
            eye.transform.position = new Vector3(body.position.x, body.position.y + 0.4f, -10f);
            eye.Render();
            RenderTexture.active = eye.targetTexture;
            var tex = new Texture2D(640, 400);
            tex.ReadPixels(new Rect(0, 0, 640, 400), 0, 0);
            tex.Apply();
            RenderTexture.active = null;
            System.IO.File.WriteAllBytes($"Temp/shots/arm_{ids[i]}_{n}.png", tex.EncodeToPNG());
            Object.Destroy(tex);
        }
        int last = -1;
        PlayerInput.Autoplay = () => new PlayerInput.Scripted { move = frame > 80 && frame < 100 ? Vector2.right : frame > 125 ? Vector2.up : Vector2.zero, attack = frame == 60 || frame == 130 };
        void Tick() {
            if (!EditorApplication.isPlaying || body == null) { Time.captureFramerate = 0; EditorApplication.update -= Tick; return; }
            if (Time.frameCount == last) return;
            last = Time.frameCount;
            if (i >= 0) {
                frame++;
                if (frame == 55) Shot(0);
                if (frame == 64) Shot(1);
                if (frame == 98) Shot(2);
                if (frame == 110) health.Drain(Mathf.Max(0, health.CurrentHP - health.MaxHP / 5));
                if (frame == 134) Shot(3);
                if (frame < 150) return;
            }
            if (++i >= ids.Length) { EditorApplication.update -= Tick; PlayerInput.Autoplay = null; Time.captureFramerate = 0; run.equippedWeapon = null; Object.Destroy(eye.gameObject); Debug.Log("[ARMS] done"); return; }
            health.Heal(9999);
            run.equippedWeapon = ids[i] == Weapon.BladeId ? null : GameManager.Instance.Assets.FindGood<Weapon>(ids[i]);
            body.position = new Vector2(x, floor + 1.19f);
            body.linearVelocity = Vector2.zero;
            player.GetComponent<PlayerState>().IsFacingRight = true;
            frame = 0;
        }
        EditorApplication.update += Tick;
    }

    // One swing of the held weapon from a standstill, then one straight after a dash, both to the right.
    // "[LUNGE] lumen-spear still=9 dashed=18". Spar must have run first: it leaves its targets standing.
    public static void Lunge(string weapon, float x, float floor) {
        var player = GameObject.FindGameObjectWithTag("Player");
        var body = player.GetComponent<Rigidbody2D>();
        var health = player.GetComponent<PlayerHealth>();
        var dummies = new List<EnemyHealth>(Object.FindObjectsByType<EnemyHealth>(FindObjectsSortMode.InstanceID));
        Tame();
        for (int i = 0; i < dummies.Count; i++) dummies[i].transform.position = new Vector3(x + 5f + i * 4f, floor + 1.2f, 0f);
        GameManager.Instance.activeRun.equippedWeapon = GameManager.Instance.Assets.FindGood<Weapon>(weapon);
        GameManager.Instance.activeRun.isDashUnlocked = true;
        Time.captureFramerate = 60;
        int round = -1, still = 0;
        float began = 0f, dashEnded = 0f;
        var movement = player.GetComponent<PlayerMovement>();
        System.Action ended = () => dashEnded = Time.time;
        movement.DashEnded += ended;
        PlayerInput.Autoplay = () => {
            float t = Time.time - began;
            bool dashing = round == 1;
            return new PlayerInput.Scripted {
                move = dashing && t < 0.6f ? Vector2.right : Vector2.zero,
                dash = dashing && t > 0.2f && t < 0.3f,
                attack = dashing ? dashEnded > began && Time.time < dashEnded + 0.1f : t > 0.2f && t < 0.3f
            };
        };
        void Tick() {
            if (!EditorApplication.isPlaying || body == null) { Time.captureFramerate = 0; EditorApplication.update -= Tick; return; }
            if (round >= 0 && Time.time < began + 1.2f) return;
            int most = 0;
            foreach (EnemyHealth d in dummies) most = Mathf.Max(most, 100000 - Hp(d, -1));
            if (round == 0) still = most;
            if (++round > 1) {
                Debug.Log($"[LUNGE] {weapon} still={still} dashed={most}");
                EditorApplication.update -= Tick; movement.DashEnded -= ended; PlayerInput.Autoplay = null; Time.captureFramerate = 0;
                GameManager.Instance.activeRun.equippedWeapon = null;
                return;
            }
            health.Heal(9999);
            foreach (EnemyHealth d in dummies) Hp(d, 100000);
            body.position = new Vector2(x + (round == 0 ? 2f : -6f), floor + 1.19f);
            body.linearVelocity = Vector2.zero;
            player.GetComponent<PlayerState>().IsFacingRight = true;
            began = Time.time;
        }
        EditorApplication.update += Tick;
    }

    // One lot of a new enemy against a scripted player, alone on flat ground. What the player does:
    //   stand  nothing at all           push   runs at it
    //   dash   runs and dashes at it    fight  runs at it and swings
    // Says when and how much each side was hurt, and what a blow of 1 from the front and from behind
    // does each second. Pictures at the given times: Temp/shots/duel_<n>.png.
    public static void Duel(List<GameObject> foes, string mode, float seconds, params float[] pictures) {
        GameObject player = GameObject.FindGameObjectWithTag("Player");
        var body = player.GetComponent<Rigidbody2D>();
        var health = player.GetComponent<PlayerHealth>();
        int Hp(GameObject foe) => foe.activeSelf ? new SerializedObject(foe.GetComponent<EnemyHealth>()).FindProperty("hp").intValue : 0;
        var left = foes.ConvertAll(Hp);
        float began = Time.time, startX = body.position.x, least = startX, most = startX, nextProbe = 0f;
        int lost = 0, last = health.CurrentHP, shot = 0, frame = -1, tick = 0;
        string log = "", probe = "";
        Time.captureFramerate = 60;
        PlayerInput.Autoplay = () => {
            var s = new PlayerInput.Scripted();
            GameObject foe = foes.Find(f => f != null && f.activeSelf);
            if (mode == "stand" || foe == null) return s;
            float dx = foe.transform.position.x - body.position.x;
            s.move = new Vector2(mode == "fight" && Mathf.Abs(dx) < 2.2f ? Mathf.Sign(dx) * 0.01f : Mathf.Sign(dx), 0f);
            s.attack = mode == "fight" && tick % 2 == 0;
            s.dash = mode == "dash" && tick % 60 < 5;
            return s;
        };
        void Tick() {
            if (!EditorApplication.isPlaying || body == null) { Time.captureFramerate = 0; EditorApplication.update -= Tick; return; }
            if (Time.frameCount == frame) return;
            frame = Time.frameCount;
            tick++;
            float t = Time.time - began;
            if (health.CurrentHP < last) { lost += last - health.CurrentHP; log += $"{t:0.0}s hurt {last - health.CurrentHP} | "; }
            if (health.CurrentHP < 50) health.Heal(100);
            last = health.CurrentHP;
            least = Mathf.Min(least, body.position.x);
            most = Mathf.Max(most, body.position.x);
            for (int i = 0; i < foes.Count; i++) {
                int hp = Hp(foes[i]);
                if (hp < left[i]) log += hp == 0 ? $"{t:0.0}s foe {i} DEAD | " : $"{t:0.0}s foe {i} -{left[i] - hp} | ";
                left[i] = hp;
            }
            if (t > nextProbe && foes[0].activeSelf && foes[0].TryGetComponent(out IArmoured iron)) {
                nextProbe += 0.5f;
                Vector2 me = foes[0].transform.position;
                float side = Mathf.Sign(body.position.x - me.x);
                probe += $"{iron.Soak(1, me + new Vector2(side * 4f, 1f))}/{iron.Soak(1, me + new Vector2(-side * 4f, 1f))} ";
            }
            if (shot < pictures.Length && t > pictures[shot]) ScreenCapture.CaptureScreenshot($"Temp/shots/duel_{shot++}.png");
            if (t < seconds && foes.Exists(f => f.activeSelf)) return;
            EditorApplication.update -= Tick;
            PlayerInput.Autoplay = null;
            Time.captureFramerate = 0;
            foes.ForEach(Object.Destroy);
            Debug.Log($"[FIGHT] {mode} {t:0.0}s, lost {lost}, player x {startX:0} went {least:0.0}..{most:0.0} | {log} blows front/behind each half second: {probe}");
        }
        EditorApplication.update += Tick;
    }

    // Flat ground with nobody else on it.
    public static void Arena(float x, float floor) {
        foreach (EnemyHealth e in Object.FindObjectsByType<EnemyHealth>(FindObjectsSortMode.None)) e.gameObject.SetActive(false);
        GameObject player = GameObject.FindGameObjectWithTag("Player");
        player.transform.position = new Vector3(x, floor + 1.3f, 0f);
        player.GetComponent<Rigidbody2D>().linearVelocity = Vector2.zero;
        Physics2D.SyncTransforms();
    }

    // What each layer of the map costs: a frame with everything, then with one part hidden at a time.
    public static void Cost(string root = "Mire") {
        var sets = new List<(string name, List<GameObject> parts)> { ("nothing", new List<GameObject>()) };
        var rocks = new List<GameObject>();
        foreach (MeshRenderer m in Object.FindFirstObjectByType<TerrainSkin>().GetComponentsInChildren<MeshRenderer>()) rocks.Add(m.gameObject);
        sets.Add(("Rock", rocks));
        foreach (Transform t in GameObject.Find(root).transform) if (t.GetComponentsInChildren<Renderer>().Length > 5) sets.Add((t.name, new List<GameObject> { t.gameObject }));
        int s = 0, f = 0, last = -1;
        double began = 0;
        string log = "";
        int sync = QualitySettings.vSyncCount, target = Application.targetFrameRate;
        QualitySettings.vSyncCount = 0;
        Application.targetFrameRate = -1;
        void Tick() {
            if (!EditorApplication.isPlaying) { EditorApplication.update -= Tick; return; }
            if (Time.frameCount == last) return;
            last = Time.frameCount;
            if (f == 0) sets[s].parts.ForEach(g => g.SetActive(false));
            if (f == 15) began = EditorApplication.timeSinceStartup;
            if (++f < 95) return;
            log += $"without {sets[s].name}: {(EditorApplication.timeSinceStartup - began) * 1000 / 80:0.0} ms | ";
            sets[s].parts.ForEach(g => g.SetActive(true));
            f = 0;
            if (++s < sets.Count) return;
            EditorApplication.update -= Tick;
            QualitySettings.vSyncCount = sync;
            Application.targetFrameRate = target;
            Debug.Log("[FPS] " + log);
        }
        EditorApplication.update += Tick;
    }

    // A target must not hit back: at a fifth of his health one touch ends the test. Switching a brain
    // off does not stop an attack already running.
    private static void Tame() {
        foreach (EnemyHealth e in Object.FindObjectsByType<EnemyHealth>(FindObjectsInactive.Include, FindObjectsSortMode.None))
            foreach (MonoBehaviour m in e.transform.root.GetComponentsInChildren<MonoBehaviour>(true)) {
                if (m == e) continue;
                m.StopAllCoroutines();
                if (m is EnemyHitbox) m.enabled = false;
            }
    }

    // The first blow after standing by, then one straight after it: "[DRAW] steady drawn=.. next=..".
    public static void Draw(string weapon, float x, float floor) {
        var player = GameObject.FindGameObjectWithTag("Player");
        var body = player.GetComponent<Rigidbody2D>();
        var health = player.GetComponent<PlayerHealth>();
        var dummies = new List<EnemyHealth>(Object.FindObjectsByType<EnemyHealth>(FindObjectsSortMode.InstanceID));
        Tame();
        for (int i = 0; i < dummies.Count; i++) dummies[i].transform.position = new Vector3(x + 3f + i * 8f, floor + 1.2f, 0f);
        GameManager.Instance.activeRun.equippedWeapon = GameManager.Instance.Assets.FindGood<Weapon>(weapon);
        Time.captureFramerate = 60;
        int round = 0, frame = -1, first = 0, last = -1;
        PlayerInput.Autoplay = () => new PlayerInput.Scripted { attack = frame == 100 || frame == 150 };
        void Tick() {
            if (!EditorApplication.isPlaying || body == null) { Time.captureFramerate = 0; EditorApplication.update -= Tick; return; }
            if (Time.frameCount == last) return;
            last = Time.frameCount;
            frame++;
            int Most() { int m = 0; foreach (EnemyHealth d in dummies) m = Mathf.Max(m, 100000 - Hp(d, -1)); return m; }
            if (frame == 0) {
                health.Heal(9999);
                if (round == 1) health.Drain(Mathf.RoundToInt(health.MaxHP * 0.8f));
                foreach (EnemyHealth d in dummies) Hp(d, 100000);
                body.position = new Vector2(x, floor + 1.19f);
                body.linearVelocity = Vector2.zero;
                player.GetComponent<PlayerState>().IsFacingRight = true;
            }
            if (frame == 145) first = Most();
            if (frame < 195) return;
            Debug.Log($"[DRAW] {weapon} {(round == 1 ? "ember" : "steady")} drawn={first} next={Most() - first}");
            frame = -1;
            if (++round > 1) { EditorApplication.update -= Tick; PlayerInput.Autoplay = null; Time.captureFramerate = 0; GameManager.Instance.activeRun.equippedWeapon = null; Debug.Log("[DRAW] done"); }
        }
        EditorApplication.update += Tick;
    }

    // Drops the player from each "x,feet" and dives: logs where he ends up. "[DIVE] 217,-4 -> 217.0,-26.0".
    public static void Dive(string spots) {
        GameManager.Instance.activeRun.isDiveUnlocked = true;
        foreach (EnemyHealth e in Object.FindObjectsByType<EnemyHealth>(FindObjectsSortMode.None)) e.gameObject.SetActive(false);
        Time.captureFramerate = 60;
        var body = GameObject.FindGameObjectWithTag("Player").GetComponent<Rigidbody2D>();
        var dive = body.GetComponentInChildren<LightDive>();
        System.IO.Directory.CreateDirectory("Temp/shots");
        bool was = false;
        string[] list = spots.Split(';');
        int i = -1;
        float began = 0f;
        PlayerInput.Autoplay = () => new PlayerInput.Scripted { move = Vector2.down, dash = Time.time > began + 0.15f && Time.time < began + 0.3f };
        void Tick() {
            if (!EditorApplication.isPlaying) { EditorApplication.update -= Tick; return; }
            // A picture of every landing: Temp/shots/dive_0.png and so on.
            if (was && !dive.Diving) ScreenCapture.CaptureScreenshot($"Temp/shots/dive_{i}.png");
            was = dive.Diving;
            if (i >= 0 && Time.time < began + 1.6f) return;
            if (i >= 0) Debug.Log($"[DIVE] {list[i].Trim()} -> {body.position.x:0.0},{body.position.y - 1.19f:0.0}");
            if (++i >= list.Length) { EditorApplication.update -= Tick; PlayerInput.Autoplay = null; Time.captureFramerate = 0; Debug.Log("[DIVE] done"); return; }
            string[] p = list[i].Trim().Split(',');
            body.position = new Vector2(float.Parse(p[0], CultureInfo.InvariantCulture), float.Parse(p[1], CultureInfo.InvariantCulture) + 1.19f);
            body.linearVelocity = Vector2.zero;
            began = Time.time;
        }
        EditorApplication.update += Tick;
    }

    // Reads an enemy's health, or sets it first when given one.
    private static int Hp(EnemyHealth e, int set) {
        var so = new SerializedObject(e);
        SerializedProperty hp = so.FindProperty("hp");
        if (set >= 0) { hp.intValue = set; so.ApplyModifiedPropertiesWithoutUndo(); }
        return hp.intValue;
    }

    // The Forge Warden. "stand" takes everything, "fight" jumps, strikes and shoots the open door.
    // Starts him at a share of his health, so a late phase can be seen without the early ones.
    // Logs what every move cost, and takes a picture of each move: Temp/shots/w_<Move>.png.
    public static void Warden(string mode, float seconds, float health = 1f) {
        System.IO.Directory.CreateDirectory("Temp/shots");
        var body = GameObject.FindGameObjectWithTag("Player").GetComponent<Rigidbody2D>();
        var hp = body.GetComponent<PlayerHealth>();
        var user = body.GetComponentInChildren<PlayerActiveAbility>();
        var move = body.GetComponent<PlayerMovement>();
        var bolt = AssetDatabase.LoadAssetAtPath<ProjectileAbility>("Assets/Data/Abilities/ProjectileAbility.asset");
        var boss = Object.FindFirstObjectByType<ForgeWarden>();
        var his = boss.GetComponentInChildren<MireMotherHealth>();
        while (his.Normalized > health) { his.TakeBurn(5, body.position); }
        hp.Heal(100);
        body.position = new Vector2(230f, 31.3f);
        body.linearVelocity = Vector2.zero;
        var cost = new Dictionary<string, int>();
        var seen = new Dictionary<string, int>();
        string doing = "";
        int last = hp.CurrentHP, lost = 0, bolts = 0, staggers = 0;
        float began = Time.time, since = 0f, jumpUntil = 0f, swing = 0f, shot = 0f;
        bool done = false, pictured = true;
        PlayerInput.Autoplay = () => {
            var s = new PlayerInput.Scripted();
            if (done) return s;
            string now = boss != null ? boss.Doing : "Dead";
            if (now != doing) {
                doing = now; since = Time.time; pictured = now == "";
                if (now != "") seen[now] = seen.TryGetValue(now, out int c) ? c + 1 : 1;
                if (now == "Staggered") staggers++;
            }
            if (!pictured && Time.time > since + (doing == "Staggered" ? 0.8f : 1.25f)) { pictured = true; ScreenCapture.CaptureScreenshot($"Temp/shots/w_{doing}.png"); }
            if (hp.CurrentHP < last) { lost += last - hp.CurrentHP; string k = doing == "" ? "between" : doing; cost[k] = (cost.TryGetValue(k, out int c) ? c : 0) + last - hp.CurrentHP; }
            if (hp.CurrentHP < 40) hp.Heal(60);
            last = hp.CurrentHP;
            if (boss == null || his.IsDead || Time.time > began + seconds) {
                done = true;
                string log = "";
                foreach (var k in seen) log += $"{k.Key} x{k.Value} cost {(cost.TryGetValue(k.Key, out int c) ? c : 0)} | ";
                Debug.Log($"[WALK] warden {mode}: {Time.time - began:0.0}s, he has {his.CurrentHP}, player lost {lost}, between {(cost.TryGetValue("between", out int b) ? b : 0)}, bolts {bolts}, staggers {staggers}, x {body.position.x:0.0} | {log}");
                return s;
            }
            if (mode == "stand") return s;

            float x = body.position.x, gap = boss.transform.position.x - x, dir = Mathf.Sign(gap), far = Mathf.Abs(gap);
            bool ground = move.LastOnGroundTime > 0.05f;
            float want = far > 3.4f ? dir : 0f;
            if (doing == "Slam" && far < 6f && Time.time < since + 1f) want = -dir;
            if (doing == "Leap") want = -dir;
            if (x < 226f) want = 1f;
            if (x > 264f) want = -1f;
            foreach (WardenShock w in Object.FindObjectsByType<WardenShock>(FindObjectsSortMode.None))
                if (Mathf.Abs(w.transform.position.x - x) < 4.5f && ground) jumpUntil = Time.time + 0.4f;
            if (boss.DoorOpen && Time.time > shot + 1.6f && Time.time > since + 0.4f) {
                want = dir;
                if (user.AimDirection.x * dir > 0f) { bolt.Fire(user); bolts++; shot = Time.time; }
            }
            if (far < 5f && want == 0f && user.AimDirection.x * dir < 0f) want = dir;
            s.move = new Vector2(want, 0f);
            s.jump = Time.time < jumpUntil;
            if (far < 4.6f && Time.time > swing) { s.attack = true; swing = Time.time + 0.32f; }
            return s;
        };
    }

    // Any boss of the later regions, whichever is in the scene. "stand" takes everything, "fight"
    // closes in, strikes and jumps what runs along the floor. Pictures: Temp/shots/b_<Move>.png.
    public static void Boss(string mode, float seconds, float share = 1f) {
        System.IO.Directory.CreateDirectory("Temp/shots");
        var body = GameObject.FindGameObjectWithTag("Player").GetComponent<Rigidbody2D>();
        var hp = body.GetComponent<PlayerHealth>();
        var user = body.GetComponentInChildren<PlayerActiveAbility>();
        var move = body.GetComponent<PlayerMovement>();
        var boss = Object.FindFirstObjectByType<RegionBoss>();
        while (boss.Health.Normalized > share) boss.Health.TakeBurn(5, body.position);
        Bounds door = Object.FindFirstObjectByType<RegionEncounter>().GetComponent<Collider2D>().bounds;
        float left = door.min.x + 1f, right = left + 34f;
        hp.Heal(100);
        body.position = new Vector2(door.center.x, door.min.y + 1.3f);
        body.linearVelocity = Vector2.zero;
        var cost = new Dictionary<string, int>();
        var seen = new Dictionary<string, int>();
        string doing = "";
        int last = hp.CurrentHP, lost = 0, blows = 0, his = boss.Health.CurrentHP, near = 0, ticks = 0;
        float began = Time.time, since = 0f, jumpUntil = 0f, swing = 0f;
        bool done = false, pictured = true;
        PlayerInput.Autoplay = () => {
            var s = new PlayerInput.Scripted();
            if (done) { if (hp != null && hp.CurrentHP < 60) hp.Heal(100); return s; }
            string now = boss != null ? boss.Doing : "Dead";
            if (now != doing) {
                doing = now; since = Time.time; pictured = now == "";
                if (now != "") seen[now] = seen.TryGetValue(now, out int c) ? c + 1 : 1;
            }
            if (!pictured && Time.time > since + 0.9f) { pictured = true; ScreenCapture.CaptureScreenshot($"Temp/shots/b_{doing}.png"); }
            if (boss != null && boss.Health.CurrentHP < his) { blows++; his = boss.Health.CurrentHP; }
            if (boss != null) { ticks++; if (Mathf.Abs(boss.transform.position.x - body.position.x) < 4.6f && boss.transform.position.y - body.position.y < 2f) near++; }
            if (hp.CurrentHP < last) { lost += last - hp.CurrentHP; string k = doing == "" ? "between" : doing; cost[k] = (cost.TryGetValue(k, out int c) ? c : 0) + last - hp.CurrentHP; }
            if (hp.CurrentHP < 40) hp.Heal(60);
            last = hp.CurrentHP;
            if (boss == null || boss.Health.IsDead || Time.time > began + seconds) {
                done = true;
                string log = "";
                foreach (var k in seen) log += $"{k.Key} x{k.Value} cost {(cost.TryGetValue(k.Key, out int c) ? c : 0)} | ";
                Debug.Log($"[WALK] boss {mode}: {Time.time - began:0.0}s, it has {(boss != null ? boss.Health.CurrentHP : 0)}, player lost {lost}, blows {blows}, in reach {100 * near / Mathf.Max(1, ticks)}%, between {(cost.TryGetValue("between", out int b) ? b : 0)}, x {body.position.x:0.0} | {log}");
                return s;
            }
            if (mode == "stand") return s;
            float x = body.position.x, gap = boss.transform.position.x - x, dir = Mathf.Sign(gap), far = Mathf.Abs(gap);
            float want = far > 3f ? dir : 0f;
            if (x < left) want = 1f;
            if (x > right) want = -1f;
            foreach (WardenShock w in Object.FindObjectsByType<WardenShock>(FindObjectsSortMode.None))
                if (Mathf.Abs(w.transform.position.x - x) < 4.5f && move.LastOnGroundTime > 0.05f) jumpUntil = Time.time + 0.4f;
            foreach (Upthrust u in Object.FindObjectsByType<Upthrust>(FindObjectsSortMode.None))
                if (Mathf.Abs(u.transform.position.x - x) < 1.8f) want = Mathf.Sign(x - u.transform.position.x + 0.01f);
            if (far < 5f && want == 0f && user.AimDirection.x * dir < 0f) want = dir;
            s.move = new Vector2(want, 0f);
            s.jump = Time.time < jumpUntil;
            if (far < 4.6f && Time.time > swing) { s.attack = true; swing = Time.time + 0.32f; }
            return s;
        };
    }

    // Pulls the weapon out of the grave in this scene and fights for it. Ends with "shrine:".
    public static void Shrine(float reach = 2f, float room = 8f) {
        SoundManager.Heard.Clear();
        var shrine = Object.FindFirstObjectByType<WeaponShrine>();
        Arena(shrine.transform.position.x - 1f, shrine.transform.position.y);
        var body = GameObject.FindGameObjectWithTag("Player").GetComponent<Rigidbody2D>();
        var hp = body.GetComponent<PlayerHealth>();
        float began = Time.time;
        int tick = 0, healed = 0;
        bool asked = false, shot = false;
        PlayerInput.Autoplay = () => {
            var s = new PlayerInput.Scripted();
            tick++;
            EnemyHealth foe = null;
            float d = 28f;
            foreach (EnemyHealth e in Object.FindObjectsByType<EnemyHealth>(FindObjectsSortMode.None)) {
                float k = Vector2.Distance(e.transform.position, body.position);
                if (k < d) { d = k; foe = e; }
            }
            if (foe == null) return s;
            Vector2 to = (Vector2)foe.transform.position - body.position;
            float home = body.position.x - shrine.transform.position.x, move = Mathf.Sign(to.x) * (Mathf.Abs(to.x) < reach ? 0.01f : 1f);
            if (home * move > 0f && Mathf.Abs(home) > room) move = 0f;
            s.move = new Vector2(move, to.y > 2f && Mathf.Abs(to.x) < 2.5f ? 1f : 0f);
            s.attack = tick % 2 == 0;
            s.jump = to.y > 2.5f && tick % 50 < 20;
            return s;
        };
        void Tick() {
            if (!EditorApplication.isPlaying || body == null) { EditorApplication.update -= Tick; Debug.Log("[WALK] shrine: player gone"); return; }
            float t = Time.time - began;
            if (!asked && t > 1f) { asked = true; shrine.SendMessage("Interact"); }
            if (!shot && t > 3.4f) { shot = true; ScreenCapture.CaptureScreenshot($"Temp/shots/shrine_{shrine.gameObject.scene.name}.png"); }
            if (t > 2.5f && hp.CurrentHP < 20) { hp.Heal(20); healed++; }
            if (t < 50f && (t < 4f || shrine.Fighting)) return;
            EditorApplication.update -= Tick;
            PlayerInput.Autoplay = null;
            string heard = "";
            foreach (var pair in SoundManager.Heard) heard += $" {pair.Key}:{pair.Value}";
            Debug.Log($"[WALK] shrine: {t:0.0}s fighting {shrine.Fighting}, standing {shrine.Standing}, weapons {GameManager.Instance.activeRun.ownedWeapons.Count}, healed {healed}, sounds{heard}");
        }
        EditorApplication.update += Tick;
    }

    public static void Forget(params string[] events) {
        foreach (string e in events) {
            GameManager.Instance.activeRun.seenEvents.Remove(e);
            GameManager.Instance.activeRun.brokenWalls.Remove(e);
        }
    }

    public static void Walk(string route, bool enemies = false) {
        GameRunProfile run = GameManager.Instance.activeRun;
        run.isDashUnlocked = true;
        run.isDoubleJumpUnlocked = run.isWallJumpUnlocked = false;
        if (!enemies) foreach (EnemyHealth e in Object.FindObjectsByType<EnemyHealth>(FindObjectsSortMode.None)) e.gameObject.SetActive(false);

        var goals = new List<(float x, float y, string mode, float at, float extra)>();
        float F(string s) => float.Parse(s, CultureInfo.InvariantCulture);
        foreach (string part in route.Split(';')) {
            string[] p = part.Trim().Split(',');
            if (p.Length < 3) continue;
            bool number = float.TryParse(p[2], NumberStyles.Float, CultureInfo.InvariantCulture, out float at);
            goals.Add((F(p[0]), F(p[1]), number ? "pass" : p[2].Trim(), at, p.Length > 3 ? F(p[3]) : 0f));
        }

        GameObject player = GameObject.FindGameObjectWithTag("Player");
        var body = player.GetComponent<Rigidbody2D>();
        var move = player.GetComponent<PlayerMovement>();
        var health = player.GetComponent<PlayerHealth>();
        int g = 0, stuck = 0, lost = 0, last = health.CurrentHP;
        float started = Time.time, jumpUntil = 0f, dashAt = -1f, peak = -999f;
        bool used = false, done = false;
        string log = "";
        Report = "running";

        void Next() { g++; started = Time.time; jumpUntil = 0f; dashAt = -1f; used = false; peak = -999f; }

        PlayerInput.Autoplay = () => {
            var s = new PlayerInput.Scripted();
            // Twice as fast; the physics step stays the same, so the jumps do too.
            if (Time.timeScale == 1f) Time.timeScale = done ? 1f : 2f;
            if (done || player == null) return s;
            if (health.CurrentHP < last) lost += last - health.CurrentHP;
            if (health.CurrentHP < 50) health.Heal(100);
            last = health.CurrentHP;
            if (g >= goals.Count) {
                done = true;
                Time.timeScale = 1f;
                Report = $"stuck={stuck} health lost={lost} {log}";
                Debug.Log("[WALK] " + Report);
                return s;
            }

            var goal = goals[g];
            if (goal.mode == "at") { body.position = new Vector2(goal.x, goal.y + 1.3f); body.linearVelocity = Vector2.zero; Next(); return s; }

            float x = body.position.x, feet = body.position.y - 1.19f;
            peak = Mathf.Max(peak, feet);
            bool ground = move.LastOnGroundTime > 0.1f;
            bool there = ground && Mathf.Abs(x - goal.x) < 1.4f && Mathf.Abs(feet - goal.y) < 0.6f;
            if (there && goal.mode == "feed")
                foreach (CheckPoint c in Object.FindObjectsByType<CheckPoint>(FindObjectsSortMode.None))
                    if (!c.Discovered && Mathf.Abs(c.transform.position.x - goal.x) < 2f && Mathf.Abs(c.transform.position.y - goal.y) < 6f) c.SendMessage("Interact");
            if (there && goal.mode == "feed")
                foreach (HungryLamp l in Object.FindObjectsByType<HungryLamp>(FindObjectsSortMode.None))
                    if (Mathf.Abs(l.transform.position.x - goal.x) < 2f && Mathf.Abs(l.transform.position.y - goal.y) < 2f) l.SendMessage("Interact");
            if (there) { Next(); return s; }
            if (Time.time - started > 9f) {
                stuck++;
                log += $"| {g}: ({goal.x},{goal.y}) stopped at ({x:0.0},{feet:0.0}) peak {peak:0.0} ";
                body.position = new Vector2(goal.x, goal.y + 1.3f);
                body.linearVelocity = Vector2.zero;
                Next();
                return s;
            }

            bool risen = feet > goal.y - 0.2f;
            float tx = (goal.mode == "over" || goal.mode == "leap") && !risen ? goal.extra : goal.x, dir = Mathf.Sign(tx - x);
            s.move = new Vector2(Mathf.Abs(tx - x) < 0.2f ? 0f : dir, 0f);
            bool want = goal.mode == "jump" ? goal.y > feet + 0.5f
                : goal.mode == "leap" ? !used
                : goal.mode == "over" ? !risen && Mathf.Abs(x - tx) < 0.5f
                : goal.mode == "pass" && !used && (dir > 0f ? x >= goal.at && x < goal.at + 1.5f : x <= goal.at && x > goal.at - 1.5f);
            if (ground && want && Time.time > jumpUntil + 0.1f) {
                jumpUntil = Time.time + 0.7f;
                used = true;
                if (goal.mode == "pass" && goal.extra > 0f) dashAt = Time.time + goal.extra;
            }
            s.jump = Time.time < jumpUntil;
            s.dash = dashAt > 0f && Time.time > dashAt && Time.time < dashAt + 0.2f;
            return s;
        };
    }

    // A new game in slot 3, from the first scene to the credits. It meets every boss in the order of
    // the story, through the door and the trigger the player uses, wears it down at a steady pace, then
    // saves, loads and looks at what is left. The fights themselves are tested by Boss and Warden.
    // One line for each step, then "[WALK] story: ..." with everything that was wrong.
    public static void Story() {
        Report = "running";
        GameManager.Instance.StartCoroutine(StoryRoutine());
    }

    private static System.Collections.IEnumerator StoryRoutine() {
        var wrong = new List<string>();
        float began = Time.realtimeSinceStartup;
        GameManager game = GameManager.Instance;
        PlayerInput.Autoplay = () => new PlayerInput.Scripted();
        SaveSystem.SaveRun(2, new GameRunProfile { freshRun = true }.ToSave());
        game.LoadProfile(2);
        yield return Settle("Emberfall");
        void Check(bool good, string what) { Debug.Log($"[STORY] {(good ? "ok   " : "WRONG")} {what}"); if (!good) wrong.Add(what); }
        Check(Scene() == "Emberfall" && game.activeRun.defeatedBosses.Count == 0, "a new game opens in Emberfall with nothing beaten");

        foreach ((string scene, string door, string boss, AbilityType[] gifts) in new[] {
            ("Town", "Town_1", "Weigher", new[] { AbilityType.Dash }),
            ("Glass", "Glass_0", "FirstGardener", new AbilityType[0]),
            ("Street", "Mire_1", "MireMother", new[] { AbilityType.Dive }),
            ("CinderWorks", "Cinder_1", "ForgeWarden", new[] { AbilityType.WallJump }),
            ("Spires", "Spires_1", "HarpyMatriarch", new[] { AbilityType.Glide, AbilityType.DoubleJump }),
            ("DimArchive", "Archive_1", "HollowLibrarian", new[] { AbilityType.Lantern }),
            ("MirrorLake", "Lake_1", "MirrorKnight", new AbilityType[0]),
        }) {
            game.GoToScene(scene, door);
            yield return Settle(scene);
            Check(Scene() == scene, "in " + scene);
            Component arena = Arena();
            if (arena == null) { Check(false, "no boss room in " + scene); continue; }
            yield return Fight(arena);
            yield return new WaitForSecondsRealtime(4f);
            Dismiss();
            // Light Dive is not the Mother's to give: it lies behind her.
            if (scene == "Street") foreach (Reward prize in Object.FindObjectsByType<Reward>(FindObjectsSortMode.None)) if (prize.name.EndsWith("street_light_dive")) {
                Put(prize.transform.position.x, prize.transform.position.y - 2.1f);
                yield return new WaitForSecondsRealtime(1.5f);
                prize.SendMessage("Interact");
                yield return new WaitForSecondsRealtime(1.5f);
            }
            Dismiss();
            string id = boss != "" ? boss : string.Join(",", game.activeRun.defeatedBosses);
            Check(game.activeRun.defeatedBosses.Count > 0 && (boss == "" || game.activeRun.defeatedBosses.Contains(boss)), $"{scene}: '{id}' is written down");
            foreach (AbilityType a in gifts) Check(game.activeRun.IsAbilityUnlocked(a), $"{scene} gives {a}");
            int beaten = game.activeRun.defeatedBosses.Count;
            game.SaveNow();
            game.LoadProfile(2);
            yield return Settle("");
            Check(game.activeRun.defeatedBosses.Count == beaten, $"after loading, {beaten} beaten");
            foreach (AbilityType a in gifts) Check(game.activeRun.IsAbilityUnlocked(a), $"after loading, still has {a}");
            game.GoToScene(scene, door);
            yield return Settle(scene);
            Check(Foe() == null, $"the boss of {scene} stays dead");
        }

        // The seals, the stair, the King.
        game.GoToScene("Glass", "Right_4");
        yield return Settle("Glass");
        SealGate gate = Object.FindFirstObjectByType<SealGate>();
        Check(gate != null, "the seal gate stands");
        if (gate != null) {
            Put(gate.transform.position.x + 5f, gate.transform.position.y);
            yield return new WaitForSeconds(9f);
            Check(game.HasSeenEvent("seal_gate_open"), "five seals open it");
            ScreenCapture.CaptureScreenshot("Temp/shots/story_gate.png");
            Collider2D wall = gate == null ? null : gate.GetComponentInChildren<Collider2D>();
            Check(wall == null || !wall.enabled || !wall.gameObject.activeInHierarchy, "nothing blocks the way behind it");
        }
        yield return Through("Right_2", "Ascent");
        Check(Scene() == "Ascent", "the door behind the gate leads to the Last Stair");
        yield return Through("Ascent_2", "Finish");
        Check(Scene() == "Finish", "the top of the stair leads to the King");
        KingThrone throne = Object.FindFirstObjectByType<KingThrone>();
        Check(throne != null, "the King is on his throne");
        if (throne != null) {
            Put(throne.transform.position.x - 2f, throne.transform.position.y);
            yield return new WaitForSeconds(1f);
            throne.SendMessage("Interact");
            yield return Fight(throne);
            Check(game.activeRun.defeatedBosses.Contains("KingOfLum"), "the King falls and it is written down");
            float asked = Time.realtimeSinceStartup;
            bool shown = false, pictured = false;
            while (Time.realtimeSinceStartup - asked < 60f) {
                if (DialogueManager.IsDialogueActive) { yield return new WaitForSecondsRealtime(0.4f); if (DialogueManager.IsDialogueActive) DialogueManager.Instance.SendMessage("HandleAdvance"); }
                if (UIState.CutsceneActive) { shown = true; if (!pictured) { pictured = true; yield return new WaitForSecondsRealtime(4f); ScreenCapture.CaptureScreenshot("Temp/shots/story_credits.png"); } }
                else if (shown) break;
                yield return null;
            }
            Check(shown, "the credits play");
            Check(!UIState.CutsceneActive && Time.timeScale > 0f, "and the game is handed back");
            game.SaveNow();
            game.LoadProfile(2);
            yield return Settle("");
            Check(game.activeRun.defeatedBosses.Contains("KingOfLum"), "after loading, the King is still beaten");
        }
        Report = $"story: {wrong.Count} wrong, {Time.realtimeSinceStartup - began:0} s" + (wrong.Count > 0 ? " | " + string.Join(" | ", wrong) : "");
        Debug.Log("[WALK] " + Report);
    }

    // Stands in every fight with nothing pressed and photographs it, to see whether a blow can be seen coming.
    // Temp/tour/Boss<scene>_<n>.png, laid out by Tools/watch/tour.py. Ends "[TOUR] bosses done".
    public static void Bosses(string scenes = "Town,Glass,Mire,CinderWorks,Spires,DimArchive,MirrorLake,Finish", int pictures = 8, float gap = 1.3f) {
        System.IO.Directory.CreateDirectory("Temp/tour");
        GameManager.Instance.StartCoroutine(BossesRoutine(scenes.Split(','), pictures, gap));
    }

    private static System.Collections.IEnumerator BossesRoutine(string[] scenes, int pictures, float gap) {
        GameManager game = GameManager.Instance;
        PlayerInput.Autoplay = () => new PlayerInput.Scripted();
        SaveSystem.SaveRun(2, new GameRunProfile { freshRun = true }.ToSave());
        game.LoadProfile(2);
        yield return Settle("Emberfall");
        foreach (string scene in scenes) {
            game.GoToScene(scene, "");
            yield return Settle(scene);
            Component arena = scene == "Finish" ? Object.FindFirstObjectByType<KingThrone>() : Arena();
            if (arena == null) { Debug.Log("[TOUR] no fight in " + scene); continue; }
            if (arena is KingThrone) {
                Put(arena.transform.position.x - 2f, arena.transform.position.y);
                yield return new WaitForSeconds(1f);
                arena.SendMessage("Interact");
            } else {
                Bounds line = arena.GetComponentInChildren<Collider2D>().bounds;
                Put(line.center.x, line.min.y);
            }
            float asked = Time.realtimeSinceStartup;
            while (Time.realtimeSinceStartup - asked < 9f) {
                if (DialogueManager.IsDialogueActive) DialogueManager.Instance.SendMessage("HandleAdvance");
                yield return new WaitForSecondsRealtime(0.4f);
            }
            for (int i = 0; i < pictures; i++) {
                var hp = Object.FindFirstObjectByType<PlayerHealth>();
                if (hp != null && hp.CurrentHP < hp.MaxHP / 2) hp.Heal(hp.MaxHP / 3);
                ScreenCapture.CaptureScreenshot($"Temp/tour/Boss{scene}_{i}.png");
                yield return new WaitForSecondsRealtime(gap);
            }
            Debug.Log($"[TOUR] fight in {scene}: foe {Foe() != null}");
        }
        Debug.Log("[TOUR] bosses done");
    }

    // How the hero answers the hand, in seconds and units, on a bare floor far from the level: start, stop, turn, jump, being hit.
    // Compare with Docs/study/motion.md: 0.10 to run, 0.08 to stop, 0.10 to turn. "[FEEL] ..."
    public static void Feel() => GameManager.Instance.StartCoroutine(FeelRoutine());

    private static System.Collections.IEnumerator FeelRoutine() {
        const float floor = 600f;
        var player = GameObject.FindGameObjectWithTag("Player");
        var body = player.GetComponent<Rigidbody2D>();
        var ground = new GameObject("Feel floor") { layer = LayerMask.NameToLayer("Ground") };
        ground.transform.position = new Vector3(0f, floor - 1f);
        ground.AddComponent<BoxCollider2D>().size = new Vector2(600f, 2f);
        Vector2 home = body.position;
        float move = 0f; bool jump = false;
        PlayerInput.Autoplay = () => new PlayerInput.Scripted { move = new Vector2(move, 0f), jump = jump };
        var step = new WaitForFixedUpdate();
        string said = "";

        System.Collections.IEnumerator Stand() {
            move = 0f; jump = false;
            body.position = new Vector2(0f, floor + 1.3f);
            body.linearVelocity = Vector2.zero;
            for (int i = 0; i < 40; i++) yield return step;
        }
        // Seconds until the speed to the right passes a mark, counted from now.
        float took = 0f;
        System.Collections.IEnumerator Until(System.Func<bool> there, float most) {
            float from = Time.fixedTime;
            while (!there() && Time.fixedTime - from < most) yield return step;
            took = Time.fixedTime - from;
        }

        yield return Stand();
        move = 1f;
        for (int i = 0; i < 75; i++) yield return step;
        float top = body.linearVelocity.x;
        yield return Stand();
        move = 1f;
        yield return Until(() => body.linearVelocity.x >= top * 0.9f, 2f);
        said += $"top={top:0.0} start={took:0.00}";
        for (int i = 0; i < 50; i++) yield return step;
        float x = body.position.x;
        move = 0f;
        yield return Until(() => body.linearVelocity.x <= top * 0.1f, 2f);
        said += $" stop={took:0.00}";
        for (int i = 0; i < 50; i++) yield return step;
        said += $" slid={body.position.x - x:0.0}";
        move = 1f;
        for (int i = 0; i < 50; i++) yield return step;
        move = -1f;
        yield return Until(() => body.linearVelocity.x <= -top * 0.9f, 2f);
        said += $" turn={took:0.00}";

        yield return Stand();
        float low = body.position.y, high = low;
        jump = true;
        float left = Time.fixedTime;
        for (int i = 0; i < 100 && (i < 8 || body.position.y > low + 0.05f); i++) { yield return step; high = Mathf.Max(high, body.position.y); }
        said += $" up={high - low:0.0} air={Time.fixedTime - left:0.00}";
        yield return Stand();
        jump = true;
        yield return step; yield return step; yield return step;
        jump = false;
        high = low;
        for (int i = 0; i < 60; i++) { yield return step; high = Mathf.Max(high, body.position.y); }
        said += $" tap={high - low:0.0}";
        yield return Stand();
        move = 1f;
        for (int i = 0; i < 50; i++) yield return step;
        x = body.position.x;
        jump = true;
        for (int i = 0; i < 100 && (i < 8 || body.position.y > low + 0.05f); i++) yield return step;
        said += $" across={body.position.x - x:0.0}";

        foreach (float held in new[] { 0f, 1f }) {
            yield return Stand();
            yield return new WaitForSeconds(1.2f);
            x = body.position.x;
            player.GetComponent<PlayerHealth>().TakeDamage(1, body.position + Vector2.right);
            move = held;
            float furthest = 0f;
            for (int i = 0; i < 25; i++) { yield return step; furthest = Mathf.Min(furthest, body.position.x - x); }
            said += held == 0f ? $" pushed={-furthest:0.0}" : $" pushedAgainst={-furthest:0.0}";
        }

        move = 0f; jump = false;
        body.position = home;
        body.linearVelocity = Vector2.zero;
        Object.Destroy(ground);
        PlayerInput.Autoplay = null;
        Debug.Log("[FEEL] " + said);
    }

    // One enemy, photographed where it counts: its warning, the frozen picture of the first blow, the one that kills, and the
    // body a second later. Can you see in each that something happened? Temp/shots/strike_<name>.png, "[STRIKE] ...".
    public static void Strike(string foe) => GameManager.Instance.StartCoroutine(StrikeRoutine(foe));

    private static System.Collections.IEnumerator StrikeRoutine(string foe) {
        System.IO.Directory.CreateDirectory("Temp/shots");
        EnemyHealth target = null;
        foreach (EnemyHealth e in Object.FindObjectsByType<EnemyHealth>(FindObjectsSortMode.None)) if (e.name.Contains(foe)) { target = e; break; }
        if (target == null) { Debug.Log("[STRIKE] no " + foe + " here"); yield break; }
        var player = GameObject.FindGameObjectWithTag("Player");
        var body = player.GetComponent<Rigidbody2D>();
        var health = player.GetComponent<PlayerHealth>();
        bool attack = false;
        PlayerInput.Autoplay = () => new PlayerInput.Scripted { attack = attack };
        var frame = new WaitForEndOfFrame();
        var pictures = new List<Texture2D>();
        string said = "";

        void Shot() {
            Texture2D whole = ScreenCapture.CaptureScreenshotAsTexture();
            Vector3 at = Camera.allCameras[0].WorldToScreenPoint(body.position);
            int w = Mathf.Min(whole.width, whole.height * 3 / 5), h = w * 3 / 4;
            int x = Mathf.Clamp((int)at.x - w / 3, 0, whole.width - w), y = Mathf.Clamp((int)at.y - h / 3, 0, whole.height - h);
            var part = new Texture2D(w, h, TextureFormat.RGB24, false);
            part.SetPixels(whole.GetPixels(x, y, w, h));
            pictures.Add(part);
            Object.Destroy(whole);
        }

        body.position = (Vector2)target.transform.position + new Vector2(-4f, 1f);
        body.linearVelocity = Vector2.zero;
        player.GetComponent<PlayerState>().IsFacingRight = true;
        yield return new WaitForSeconds(0.4f);
        var mind = target.GetComponent<EnemyState>();
        float from = Time.time;
        while (!mind.IsAttacking && Time.time - from < 4f) yield return frame;
        said += $"noticed after {Time.time - from:0.0}";
        yield return new WaitForSeconds(0.45f);
        yield return frame;
        Shot();
        int blows = 0;
        Vector3 fell = target.transform.position;
        while (target != null && target.gameObject.activeSelf && blows < 30) {
            health.Heal(999);
            fell = target.transform.position;
            body.position = (Vector2)fell + new Vector2(-1.9f, 0.4f);
            body.linearVelocity = Vector2.zero;
            player.GetComponent<PlayerState>().IsFacingRight = true;
            attack = true;
            float asked = Time.realtimeSinceStartup;
            while (Time.timeScale > 0f && Time.realtimeSinceStartup - asked < 0.6f) yield return frame;
            attack = false;
            blows++;
            bool dead = target == null || !target.gameObject.activeSelf;
            if (Time.timeScale <= 0f && (blows == 1 || dead)) { yield return frame; Shot(); }
            while (Time.timeScale <= 0f) yield return frame;
            if (blows == 1) { yield return new WaitForSeconds(0.05f); yield return frame; Shot(); }
            yield return new WaitForSeconds(0.5f);
        }
        yield return new WaitForSeconds(1f);
        yield return frame;
        Shot();
        PlayerInput.Autoplay = null;
        if (pictures.Count == 0) yield break;
        int wide = pictures[0].width, high = pictures[0].height;
        var sheet = new Texture2D(wide * pictures.Count, high, TextureFormat.RGB24, false);
        for (int i = 0; i < pictures.Count; i++) { sheet.SetPixels(i * wide, 0, wide, high, pictures[i].GetPixels()); Object.Destroy(pictures[i]); }
        System.IO.File.WriteAllBytes($"Temp/shots/strike_{foe}.png", sheet.EncodeToPNG());
        Object.Destroy(sheet);
        Debug.Log($"[STRIKE] {foe}: {said}, {blows} blows, {pictures.Count} pictures");
    }

    // The card of a new ability holds the world still until somebody presses.
    private static void Dismiss() {
        if (AbilityGetUI.IsOpen) AbilityGetUI.Instance.SendMessage("Close");
    }

    private static string Scene() => UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;

    private static System.Collections.IEnumerator Settle(string scene) {
        float asked = Time.realtimeSinceStartup;
        yield return new WaitForSecondsRealtime(0.5f);
        while ((GameManager.Instance.IsLoading || scene != "" && Scene() != scene) && Time.realtimeSinceStartup - asked < 15f) yield return null;
        yield return new WaitForSecondsRealtime(1f);
    }

    private static void Put(float x, float y) {
        var body = GameObject.FindGameObjectWithTag("Player").GetComponent<Rigidbody2D>();
        body.position = new Vector2(x, y + 1.3f);
        body.linearVelocity = Vector2.zero;
    }

    // Walks into the door that belongs to an entrance, as the player would.
    private static System.Collections.IEnumerator Through(string entrance, string to) {
        foreach (SceneTransition t in Object.FindObjectsByType<SceneTransition>(FindObjectsSortMode.None)) {
            var e = t.GetComponent<SceneEntrance>();
            if (e == null || new SerializedObject(e).FindProperty("entranceId").stringValue != entrance) continue;
            float way = Mathf.Sign(t.GetComponent<Collider2D>().bounds.center.x - t.transform.position.x);
            Put(t.transform.position.x, t.transform.position.y - 1.2f);
            PlayerInput.Autoplay = () => new PlayerInput.Scripted { move = new Vector2(Scene() == to ? 0f : way, 0f) };
            break;
        }
        yield return Settle(to);
        PlayerInput.Autoplay = () => new PlayerInput.Scripted();
    }

    private static Component Arena() {
        Component a = Object.FindFirstObjectByType<RegionEncounter>();
        if (a == null) a = Object.FindFirstObjectByType<MireEncounter>();
        if (a == null) a = Object.FindFirstObjectByType<ForgeEncounter>();
        if (a == null) a = Object.FindFirstObjectByType<BossTrigger>();
        return a;
    }

    private static Component Foe() {
        Component f = Object.FindFirstObjectByType<MireMotherHealth>();
        if (f == null) f = Object.FindFirstObjectByType<SecretaryBirdHealth>();
        if (f == null) f = Object.FindFirstObjectByType<KingHealth>();
        return f;
    }

    // Steps over the line that starts the fight, stays alive, and wears the boss down.
    private static System.Collections.IEnumerator Fight(Component arena) {
        if (!(arena is KingThrone)) {
            var edge = arena.GetComponentInChildren<Collider2D>();
            if (edge == null) { Debug.LogError("[STORY] no trigger on " + arena.name); yield break; }
            Bounds line = edge.bounds;
            Put(line.center.x, line.min.y);
        }
        // The first gardener sleeps until the spear is pulled.
        var spear = Object.FindFirstObjectByType<SpearInHer>();
        if (spear != null && arena is RegionEncounter) { yield return new WaitForSecondsRealtime(0.5f); spear.SendMessage("Interact"); yield return new WaitForSecondsRealtime(6f); }
        var hp = GameObject.FindGameObjectWithTag("Player").GetComponent<PlayerHealth>();
        float asked = Time.realtimeSinceStartup;
        while (Time.realtimeSinceStartup - asked < 45f) {
            yield return new WaitForSecondsRealtime(0.3f);
            Dismiss();
            hp.Heal(100);
            if (DialogueManager.IsDialogueActive) { DialogueManager.Instance.SendMessage("HandleAdvance"); continue; }
            Component foe = Foe();
            if (foe == null) yield break;
            if (Time.realtimeSinceStartup - asked < 3f) continue;
            Vector2 at = hp.transform.position;
            if (foe is MireMotherHealth m) { if (m.IsDead) yield break; m.TakeBurn(6, at); }
            else if (foe is SecretaryBirdHealth b) { if (b.Normalized <= 0f) yield break; b.TakeBurn(6, at); }
            else if (foe is KingHealth k) { if (k.Normalized <= 0f) yield break; k.TakeBurn(6, at); }
        }
    }
}
