using System.Collections.Generic;
using System.Globalization;
using System.IO;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.SceneManagement;
using UnityEngine;

// The carrion bird. Its pictures come from Tools/art/practice/move.py, which also writes where the feet are in each.
// It thinks like the kiwi, so it is built out of the kiwi's prefab: only its body, its reach and its time are its own.
public static class ScavengerBuilder {
    private const string Art = "Assets/Sprites/Enemies/Scavenger/", Folder = "Assets/prefabs/Enemies/Scavenger/", Kiwi = "Assets/prefabs/Enemies/Kiwi/Kiwi.prefab";
    private const string Made = Folder + "Scavenger.prefab", Look = "Assets/mats/ScavengerLit.mat";
    private const float PixelsPerUnit = 93f;

    [MenuItem("Ashenlum/Scavenger/1 Import and build")]
    public static void Build() {
        Directory.CreateDirectory(Folder);
        var art = new Dictionary<string, Sprite>();
        foreach (string line in File.ReadAllLines("Tools/art/Scavenger.txt")) {
            string[] w = line.Split(' ');
            var importer = (TextureImporter)AssetImporter.GetAtPath(Art + w[0] + ".png");
            importer.textureType = TextureImporterType.Sprite;
            importer.spriteImportMode = SpriteImportMode.Single;
            importer.spritePixelsPerUnit = PixelsPerUnit;
            importer.alphaIsTransparency = true;
            importer.mipmapEnabled = true;
            importer.textureCompression = TextureImporterCompression.CompressedHQ;
            var how = new TextureImporterSettings();
            importer.ReadTextureSettings(how);
            how.spriteMeshType = SpriteMeshType.FullRect;
            how.spriteAlignment = (int)SpriteAlignment.Custom;
            how.spritePivot = new Vector2(float.Parse(w[1], CultureInfo.InvariantCulture), float.Parse(w[2], CultureInfo.InvariantCulture));
            importer.SetTextureSettings(how);
            importer.SaveAndReimport();
            art[w[0]] = AssetDatabase.LoadAssetAtPath<Sprite>(Art + w[0] + ".png");
        }

        // Its skin is pale by itself; it needs no bright edge to be seen.
        if (AssetDatabase.LoadAssetAtPath<Material>(Look) == null) AssetDatabase.CopyAsset("Assets/mats/EnemyFlashLit.mat", Look);
        var look = AssetDatabase.LoadAssetAtPath<Material>(Look);
        look.SetFloat("_Own", 0.8f);
        look.SetFloat("_EdgeLight", 0.1f);
        EditorUtility.SetDirty(look);

        AnimationClip Clip(string name, bool loop, float last, params (string picture, float at)[] keys) {
            string path = Art + name + ".anim";
            var clip = AssetDatabase.LoadAssetAtPath<AnimationClip>(path);
            if (clip == null) AssetDatabase.CreateAsset(clip = new AnimationClip(), path);
            clip.frameRate = 100f;
            var frames = new ObjectReferenceKeyframe[keys.Length + 1];
            for (int i = 0; i < keys.Length; i++) frames[i] = new ObjectReferenceKeyframe { time = keys[i].at, value = art[keys[i].picture] };
            frames[keys.Length] = new ObjectReferenceKeyframe { time = last, value = art[keys[keys.Length - 1].picture] };
            AnimationUtility.SetObjectReferenceCurve(clip, EditorCurveBinding.PPtrCurve("", typeof(SpriteRenderer), "m_Sprite"), frames);
            AnimationClipSettings set = AnimationUtility.GetAnimationClipSettings(clip);
            set.loopTime = loop;
            AnimationUtility.SetAnimationClipSettings(clip, set);
            EditorUtility.SetDirty(clip);
            return clip;
        }
        // The foot must stay where it is put down: one round of steps is 1.28 units long.
        AnimationClip Steps(string name, float speed) {
            float each = 1.28f / speed / 8f;
            var keys = new (string, float)[8];
            for (int i = 0; i < 8; i++) keys[i] = ("walk_" + i, i * each);
            return Clip(name, true, 8 * each, keys);
        }
        const float Stroll = 1.5f, Hunt = 2.6f;
        var clips = new Dictionary<string, AnimationClip> {
            ["Walk"] = Steps("Walk", Stroll),
            ["Chase"] = Steps("Chase", Hunt),
            ["Prepare"] = Clip("Prepare", false, 0.9f, ("warn_0", 0f), ("warn_1", 0.09f), ("warn_2", 0.18f), ("warn_3", 0.27f), ("warn_2", 0.5f), ("warn_3", 0.62f)),
            ["attack"] = Clip("Bite", false, 1.2f, ("bite_0", 0f), ("bite_1", 0.05f), ("bite_2", 0.32f), ("idle_0", 0.46f), ("idle_1", 0.64f), ("idle_2", 0.82f), ("idle_3", 1f)),
        };
        if (AssetDatabase.LoadAssetAtPath<AnimatorController>(Art + "Scavenger.controller") == null)
            AssetDatabase.CopyAsset("Assets/Sprites/Enemies/Kiwi/Kiwi.controller", Art + "Scavenger.controller");
        var mind = AssetDatabase.LoadAssetAtPath<AnimatorController>(Art + "Scavenger.controller");
        foreach (ChildAnimatorState s in mind.layers[0].stateMachine.states) { s.state.motion = clips[s.state.name]; s.state.speed = 1f; }
        EditorUtility.SetDirty(mind);
        AssetDatabase.SaveAssets();

        GameObject root = PrefabUtility.LoadPrefabContents(Kiwi);
        root.name = "Scavenger";
        GameObject bird = root.GetComponentInChildren<EnemyHealth>(true).gameObject;
        bird.name = "Scavenger";
        var sr = bird.GetComponent<SpriteRenderer>();
        sr.sprite = art["idle_0"];
        sr.sharedMaterial = look;
        bird.GetComponent<Animator>().runtimeAnimatorController = mind;

        void Area(string name, Vector2 middle, Vector2 size) {
            foreach (BoxCollider2D c in root.GetComponentsInChildren<BoxCollider2D>(true)) {
                if (c.name != name) continue;
                c.offset = middle - (c.gameObject == bird ? Vector2.zero : (Vector2)c.transform.localPosition);
                c.size = size;
            }
        }
        Area("Scavenger", new Vector2(0f, 0.15f), new Vector2(1.7f, 2.7f));
        Area("BodyHit", new Vector2(0f, 0.15f), new Vector2(1.8f, 2.7f));
        // The beak goes over whoever stands close to the body: that is where he is weak.
        Area("AttackPointRight", new Vector2(3.8f, 0.2f), new Vector2(3f, 0.9f));
        Area("AttackPointLeft", new Vector2(-3.8f, 0.2f), new Vector2(3f, 0.9f));

        var turning = new GameObject("Turning");
        turning.transform.SetParent(bird.transform, false);
        MireAssets.Set(turning.AddComponent<FollowsFacing>(), "sprite", sr);
        var neck = new GameObject("Neck") { layer = bird.layer };
        neck.transform.SetParent(turning.transform, false);
        var skin = neck.AddComponent<BoxCollider2D>();
        skin.isTrigger = true;
        skin.offset = new Vector2(2.4f, -0.25f);
        skin.size = new Vector2(3.1f, 1.3f);

        MireAssets.Set(bird.GetComponent<EnemyHealth>(), "deadPicture", art["dead_0"]);
        MireAssets.Set(bird.GetComponent<BasicEnemyAI>(), "speed", Hunt, "patrolSpeed", Stroll, "playerCheckRange", 9f, "playerStopCheckRange", 4.7f, "headAhead", 4.3f);
        MireAssets.Set(bird.GetComponent<BasicEnemyAttack>(), "lungeForce", 5f);
        PrefabUtility.SaveAsPrefabAsset(root, Made);
        PrefabUtility.UnloadPrefabContents(root);
        Debug.Log("[SCAVENGER] built");
    }

    // Takes the place of the three kiwis on the first road. EmberBuilder does the same when it builds the road anew.
    [MenuItem("Ashenlum/Scavenger/2 Put it on the first road")]
    public static void Place() {
        var scene = EditorSceneManager.OpenScene("Assets/Scenes/Emberfall.unity");
        var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(Made);
        int placed = 0;
        foreach (PersistentObject was in Object.FindObjectsByType<PersistentObject>(FindObjectsInactive.Include, FindObjectsSortMode.None)) {
            if (!was.Id.StartsWith("ember_kiwi")) continue;
            GameObject old = PrefabUtility.GetOutermostPrefabInstanceRoot(was.gameObject);
            if (old == null || PrefabUtility.GetPrefabAssetPathOfNearestInstanceRoot(old) == Made) continue;
            var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab, scene);
            go.name = old.name;
            go.transform.SetParent(old.transform.parent, false);
            go.transform.position = old.transform.position;
            MireAssets.Set(go.GetComponentInChildren<PersistentObject>(true), "id", was.Id, "persistenceType", (int)PersistenceType.Temporary);
            Object.DestroyImmediate(old);
            placed++;
        }
        EditorSceneManager.SaveScene(scene);
        Debug.Log("[SCAVENGER] placed " + placed);
    }
}
