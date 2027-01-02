using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

// Her whole fight as it was filmed (Docs/Studio/Animation/foes/Clips_weigher.json): every picture with its own time. Lays it into the prefab. Can be run again.
public static class WeigherBuilder {
    private const string Art = "Assets/Sprites/Pixel/Foes/", Notes = "Tools/art/pixel/sheets/foes/";

    [System.Serializable] private class Run { public string clip; public bool loop; public string[] frames, struck; public float[] time, way; }
    [System.Serializable] private class Book { public Run[] clips; }

    private static Dictionary<string, Sprite> Cut(string name) {
        string png = Art + name + ".png";
        ArtSheetImporter.Import(png, Notes + name + ".json", PixelWorld.DotsPerUnit);
        var importer = (TextureImporter)AssetImporter.GetAtPath(png);
        PixelThings.Sharp(importer);
        importer.SaveAndReimport();
        return ArtSheetImporter.Load(png);
    }

    private static void Fill(SerializedProperty list, IList<Sprite> with) {
        list.arraySize = with.Count;
        for (int i = 0; i < with.Count; i++) list.GetArrayElementAtIndex(i).objectReferenceValue = with[i];
    }

    private static void Fill(SerializedProperty list, float[] with, float times) {
        list.arraySize = with?.Length ?? 0;
        for (int i = 0; i < list.arraySize; i++) list.GetArrayElementAtIndex(i).floatValue = with[i] * times;
    }

    private static Sprite[] Row(Dictionary<string, Sprite> art, string name) {
        var row = new List<Sprite>();
        while (art.TryGetValue($"{name}_{row.Count}", out Sprite s)) row.Add(s);
        return row.ToArray();
    }

    [MenuItem("Ashenlum/Bosses/The Weigher: how she moves")]
    public static void Build() {
        Dictionary<string, Sprite> art = Cut("Weigher"), irons = Cut("WeigherIrons"), straw = Cut("WeigherStraw");
        Run[] runs = JsonUtility.FromJson<Book>(File.ReadAllText(Notes + "Clips_weigher.json")).clips;
        GameObject root = PrefabUtility.LoadPrefabContents(TownAssets.Boss);

        var so = new SerializedObject(root.GetComponentInChildren<SpriteClips>(true));
        SerializedProperty list = so.FindProperty("clips");
        list.arraySize = runs.Length;
        for (int i = 0; i < runs.Length; i++) {
            SerializedProperty c = list.GetArrayElementAtIndex(i);
            c.FindPropertyRelative("name").stringValue = runs[i].clip.Substring(runs[i].clip.IndexOf('/') + 1);
            c.FindPropertyRelative("loop").boolValue = runs[i].loop;
            c.FindPropertyRelative("frameTime").floatValue = runs[i].time.Average() * 0.001f;
            Fill(c.FindPropertyRelative("frames"), runs[i].frames.Select(f => art[f]).ToArray());
            Fill(c.FindPropertyRelative("struck"), (runs[i].struck ?? new string[0]).Select(f => art[f]).ToArray());
            Fill(c.FindPropertyRelative("times"), runs[i].time, 0.001f);
            Fill(c.FindPropertyRelative("way"), runs[i].way, 1f);
        }
        so.ApplyModifiedPropertiesWithoutUndo();

        so = new SerializedObject(root.GetComponent<Weigher>());
        so.FindProperty("iron").objectReferenceValue = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/prefabs/Enemies/Town/Iron.prefab").GetComponent<IronWeight>();
        Fill(so.FindProperty("strawLand"), Row(straw, "straw_land"));
        Fill(so.FindProperty("strawHop"), Row(straw, "straw_hop"));
        Fill(so.FindProperty("strawSkid"), Row(straw, "straw_skid"));
        Fill(so.FindProperty("swingOne"), Row(irons, "irons_one"));
        Fill(so.FindProperty("swingTwo"), Row(irons, "irons_two"));
        // The eye in her shadow: a sheet of its own, with its times beside it.
        Dictionary<string, Sprite> lids = Cut("WeigherEye");
        string[] rows = File.ReadAllLines(Notes + "WeigherEye.txt").Where(l => l != "").ToArray();
        SerializedProperty eyes = so.FindProperty("eyeClips");
        eyes.arraySize = rows.Length;
        for (int i = 0; i < rows.Length; i++) {
            string[] p = rows[i].Split(' ');
            SerializedProperty c = eyes.GetArrayElementAtIndex(i);
            c.FindPropertyRelative("name").stringValue = p[0];
            c.FindPropertyRelative("loop").boolValue = false;
            Fill(c.FindPropertyRelative("frames"), Row(lids, p[0]));
            Fill(c.FindPropertyRelative("times"), p.Skip(1).Select(float.Parse).ToArray(), 0.001f);
        }
        string[][] belt = File.ReadAllLines(Notes + "WeigherBelt.txt").Where(l => l != "").Select(l => l.Split(' ')).Where(p => art.ContainsKey(p[0])).ToArray();
        Fill(so.FindProperty("beltOf"), belt.Select(p => art[p[0]]).ToArray());
        SerializedProperty at = so.FindProperty("beltAt");
        at.arraySize = belt.Length;
        for (int i = 0; i < belt.Length; i++) at.GetArrayElementAtIndex(i).vector2Value = new Vector2(int.Parse(belt[i][1]), int.Parse(belt[i][2])) / 16f;
        so.ApplyModifiedPropertiesWithoutUndo();

        MireAssets.Set(root.GetComponentInChildren<MireMotherHealth>(true), "maxHp", 150);
        // The prefab is older than her new movement and would keep its old times.
        MireAssets.Set(root.GetComponent<Weigher>(), "squatTime", 0.5f, "drawTime", 0.5f, "fooledTime", 2f, "lead", 3.2f);
        // From inside her to just before the tip of the bill: between the two nobody is safe. The last of it stays free, in his favour.
        foreach (EnemyHitbox h in root.GetComponentsInChildren<EnemyHitbox>(true)) {
            if (h.name != "Scoop") continue;
            h.transform.localPosition = new Vector3(2.75f, 0.9f, 0f);
            h.GetComponent<BoxCollider2D>().size = new Vector2(5.5f, 1.6f);
        }
        root.GetComponent<Weigher>().GetComponentInChildren<SpriteRenderer>(true).sprite = art["back_0"];
        PrefabUtility.SaveAsPrefabAsset(root, TownAssets.Boss);
        PrefabUtility.UnloadPrefabContents(root);
        Debug.Log($"[WEIGHER] {runs.Length} clips, {belt.Length} belts, straw {straw.Count}, irons {irons.Count}");
    }
}
