using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using G = GlassAssets;
using M = MireAssets;

// Who lives in the tied-down sky (Tools/art/pixel/sky_foes.py draws them). Sizes in units from the soles, looking right.
public static partial class SkyAssets {
    private const string Prefabs = "Assets/prefabs/Enemies/Sky/", Place = "Assets/Sprites/Pixel/Places/Sky/";
    private static int Foe => LayerMask.NameToLayer("Enemy");
    private static int Blow => LayerMask.NameToLayer("EnemyAttack");

    [MenuItem("Ashenlum/Places/Who lives in the sky")]
    public static void Build() {
        Directory.CreateDirectory(Prefabs);
        G.skin = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/PixelFoe.mat");
        Kite();
        Walker();
        Nest();
        Debug.Log("[SKY] kite, chain walker and egg nest are ready");
    }

    private static Sprite One(string name, bool stands) {
        string path = Place + name + ".png";
        AssetDatabase.ImportAsset(path);
        PixelWorldBuilder.Sharp((TextureImporter)AssetImporter.GetAtPath(path), stands ? SpriteAlignment.BottomCenter : SpriteAlignment.Center);
        return AssetDatabase.LoadAssetAtPath<Sprite>(path);
    }

    private static GameObject Save(GameObject go) {
        GameObject made = PrefabUtility.SaveAsPrefabAsset(go, Prefabs + go.name + ".prefab");
        Object.DestroyImmediate(go);
        return made;
    }

    private static SpriteRenderer Look(Transform parent, string name, Sprite sprite, int order) {
        SpriteRenderer r = M.Renderer(new GameObject(name), sprite, order, G.skin);
        r.transform.SetParent(parent, false);
        return r;
    }

    private static void Kite() {
        Dictionary<string, Sprite> art = G.Sheet("Kite");
        GameObject go = G.Creature("Kite", art["idle_0"], 8, true, 0f, Vector2.zero, new Vector2(1.7f, 2.1f), true, 3, 5, out var sr, out var rb, out var state, out var sided);
        SpriteClips clips = M.Clips(go, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.18f, true), ["tell"] = (0.27f, false), ["dive0"] = (1f, true), ["dive1"] = (1f, true), ["dive2"] = (1f, true), ["slack"] = (0.22f, true), ["free"] = (0.2f, true) });
        EnemyHitbox nose = M.Hitbox(go.transform, "Nose", Blow, Vector2.zero, new Vector2(1.5f, 1.4f), 12);
        var cord = new GameObject("Cord").AddComponent<LineRenderer>();
        cord.transform.SetParent(go.transform, false);
        cord.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>("Assets/mats/Pixel.mat");
        cord.widthMultiplier = 1f / PixelWorld.DotsPerUnit;
        cord.startColor = cord.endColor = new Color(0.90f, 0.83f, 0.66f);
        cord.sortingOrder = 1;
        var post = new GameObject("Peg") { layer = LayerMask.NameToLayer("Breakable") };
        post.transform.SetParent(go.transform, false);
        Sprite shut = One("cord_peg_0", true), open = One("cord_peg_1", true);
        SpriteRenderer pin = Look(post.transform, "Picture", shut, 0);
        M.Box(post, new Vector2(0f, 0.5f), new Vector2(1.3f, 1.2f), true);
        var peg = post.AddComponent<KitePeg>();
        var ai = go.AddComponent<KiteAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 13f, 20f);
        M.Set(peg, "kite", ai, "picture", pin, "shut", shut, "open", open);
        M.Set(ai, "nose", nose, "cord", cord, "peg", peg, "lumens", go.GetComponentInChildren<LumenDropper>());
        Save(go);
    }

    private static void Walker() {
        Dictionary<string, Sprite> art = G.Sheet("ChainWalker");
        GameObject go = G.Creature("Chain Walker", art["idle_0"], 20, false, 6f, new Vector2(0.1f, 1.35f), new Vector2(1.7f, 2.7f), false, 7, 10, out var sr, out var rb, out var state, out var sided);
        SpriteClips clips = M.Clips(go, sr, art, "idle", new Dictionary<string, (float, bool)> {
            ["idle"] = (0.4f, true), ["walk"] = (0.17f, true), ["tell"] = (0.3f, false), ["swing"] = (0.15f, false), ["stuck"] = (0.25f, true) });
        SpriteRenderer ball = Look(go.transform, "Ball", One("iron_ball", false), 3);
        EnemyHitbox iron = M.Hitbox(ball.transform, "Iron", Blow, Vector2.zero, new Vector2(1.5f, 1.4f), 17);
        Sprite link = One("iron_link", false);
        Object[] links = Enumerable.Range(0, 9).Select(i => (Object)Look(go.transform, "Link " + i, link, 1).transform).ToArray();
        var ai = go.AddComponent<ChainWalkerAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 13f, 26f);
        M.Set(ai, "iron", iron, "ball", ball.transform, "links", links);
        Save(go);
    }

    private static void Nest() {
        var egg = new GameObject("Bad Egg") { layer = Foe };
        var ring = egg.AddComponent<CircleCollider2D>();
        ring.isTrigger = true;
        ring.radius = 0.6f;
        SpriteRenderer look = Look(egg.transform, "Look", One("egg", false), 44), mark = Look(egg.transform, "Mark", One("egg_mark", false), 43);
        EnemyHitbox splash = M.Hitbox(egg.transform, "Splash", Blow, new Vector2(0f, 0.4f), new Vector2(1.8f, 0.9f), 11);
        var falls = egg.AddComponent<SkyEgg>();
        M.Set(falls, "look", look, "mark", mark, "splash", splash, "playerLayers", 1 << 7);
        G.List(falls, "breaks", One("egg_burst_0", true), One("egg_burst_1", true), One("egg_burst_2", true));
        SkyEgg made = Save(egg).GetComponent<SkyEgg>();

        Dictionary<string, Sprite> art = G.Sheet("EggNest");
        GameObject go = G.Creature("Egg Nest", art["idle_0"], 15, false, 0f, new Vector2(0f, 1.2f), new Vector2(3.2f, 2.3f), true, 6, 9, out var sr, out var rb, out var state, out var sided);
        rb.bodyType = RigidbodyType2D.Kinematic;
        var moves = new Dictionary<string, (float, bool)> { ["idle"] = (0.7f, true), ["wake"] = (0.2f, false) };
        for (int i = 0; i < 3; i++) { moves["tell" + i] = (0.26f, false); moves["spit" + i] = (0.12f, false); }
        SpriteClips clips = M.Clips(go, sr, art, "idle", moves);
        M.Set(go.GetComponent<EnemyHealth>(), "deadPicture", art["dead_0"]);
        var ai = go.AddComponent<EggNestAI>();
        G.Senses(ai, clips, sr, state, rb, sided, 15f, 40f);
        M.Set(ai, "eggPrefab", made, "health", go.GetComponent<EnemyHealth>());
        Save(go);
    }
}
