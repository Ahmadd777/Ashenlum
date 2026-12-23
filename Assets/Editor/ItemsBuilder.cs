using System.Collections.Generic;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

// Everything money can buy, in one table: Ashenlum > Items > Build items. It makes the assets,
// registers them so saves can find them, and puts them on the shop's shelf.
public static class ItemsBuilder {
    private const string Sheet = "Assets/Sprites/Icons/Items.png";
    private const string Db = "Assets/Data/Game Asset Database.asset";
    private static Dictionary<string, Sprite> art, hands;
    private static readonly List<Object> made = new();

    [MenuItem("Ashenlum/Items/Build items")]
    public static void Build() {
        if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
        art = ArtSheetImporter.Import(Sheet, "Tools/art/Items.json", 100f);
        hands = ArtSheetImporter.Import("Assets/Sprites/Player/Weapons.png", "Tools/art/Weapons.json", 128f);
        made.Clear();

        Chart("Start", "Chart of Ashfall", 60);
        Chart("Right", "Chart of Verdant Hollow", 80);
        Chart("Mire", "Chart of the Mire", 100);
        Good<TalismanSlot>("Talismen/Talisman Slot", "talisman-slot", "Hollow Setting", "Room to wear one more talisman.", "socket");
        MireAssets.Set(made[^1], "baseCost", 400, "costIncrease", 0);

        Charm("Greedy Flame", "greedy-flame", "Double lumens near death. Half while safe.", "greedy", TalismanType.GreedyFlame, 2f, 120);
        Charm("Ember Heart", "ember-heart", "Power wakes sooner. Hits hurt you more.", "emberheart", TalismanType.EmberHeart, 0.12f, 250);
        Charm("Swift Ember", "swift-ember", "Faster strikes near death. Slower while safe.", "swift", TalismanType.SwiftEmber, 0.35f, 300);
        Charm("Last Light", "last-light", "Once per rest, survive a killing blow.", "lastlight", TalismanType.LastLight, 1f, 350);

        var fists = Good<Weapon>("Weapons/Cinder Fists", "cinder-fists", "Cinder Fists", "Fast and close. Every fourth hit is triple.", "fists");
        MireAssets.Set(fists, "price", 350, "reach", 0.6f, "width", 0.9f, "damage", 0.45f, "rate", 2f, "recoil", 0.15f, "chain", 4, "chainDamage", 3f, "emberBlast", 2.6f);
        var spear = Good<Weapon>("Weapons/Lumen Spear", "lumen-spear", "Lumen Spear", "Long and slow. Strike after a dash: double.", "spear");
        MireAssets.Set(spear, "price", 500, "reach", 1.6f, "width", 0.55f, "damage", 1.5f, "rate", 0.6f, "recoil", 0.6f, "lungeWindow", 0.3f, "lanceLength", 6f);
        var katana = Good<Weapon>("Weapons/Moonless Katana", "moonless-katana", "Moonless Katana", "Wait, then draw: the first cut is the deadly one.", "katana");
        MireAssets.Set(katana, "price", 650, "reach", 1.15f, "width", 0.8f, "damage", 0.8f, "rate", 1.15f, "recoil", 0.5f, "drawDelay", 0.9f, "drawEcho", 0.4f);
        katana.slashTint = new Color(0.8f, 0.86f, 1f);
        fists.slashTint = new Color(1f, 0.82f, 0.7f);
        spear.slashTint = new Color(0.75f, 0.88f, 1f);
        fists.swing = SoundId.SwingFist; spear.swing = SoundId.SwingSpear; katana.swing = SoundId.SwingKatana;
        var shelf = new List<Object>(made);

        // Not for sale: the blade is his already, and Kindling is behind the hut's door.
        var blade = Good<Weapon>("Weapons/Ember Blade", Weapon.BladeId, "Ember Blade", "The blade you woke with. It grows as you fade.", "blade");
        Hand(blade, "blade", 197f, 172f, false, new Color(0.77f, 0.42f, 1f));
        Hand(katana, "katana", 203f, 168f, false, new Color(0.45f, 0.6f, 1f));
        Hand(spear, "spear", 74f, 24f, true, new Color(0.62f, 0.8f, 1f));
        Hand(fists, "fists", -28f, 10f, true, new Color(1f, 0.6f, 0.36f));
        Charm("Kindling", "kindling", "Near death, every kill gives back a little life.", "kindling", TalismanType.Kindling, 5f, 0);

        Dive();
        Register();
        AssetDatabase.SaveAssets();
        Stock(shelf);
        Debug.Log($"[ItemsBuilder] {made.Count} goods made, {shelf.Count} on the shelf.");
    }

    private static T Good<T>(string file, string id, string title, string text, string icon) where T : ShopGood {
        string path = $"Assets/Data/{file}.asset";
        string folder = System.IO.Path.GetDirectoryName(path).Replace('\\', '/');
        if (!AssetDatabase.IsValidFolder(folder)) AssetDatabase.CreateFolder("Assets/Data", System.IO.Path.GetFileName(folder));

        var good = AssetDatabase.LoadAssetAtPath<T>(path);
        if (good == null) {
            good = ScriptableObject.CreateInstance<T>();
            AssetDatabase.CreateAsset(good, path);
        }
        good.id = id;
        good.displayName = title;
        good.description = text;
        good.icon = art[icon];
        EditorUtility.SetDirty(good);
        made.Add(good);
        return good;
    }

    private static void Hand(Weapon w, string sprite, float idle, float run, bool thrusts, Color light) {
        w.held = hands[sprite];
        w.idleAngle = idle;
        w.runAngle = run;
        w.thrusts = thrusts;
        w.light = light;
        EditorUtility.SetDirty(w);
    }

    private static void Chart(string scene, string title, int price) {
        var c = Good<AreaChart>("Charts/" + title, "chart-" + scene.ToLowerInvariant(), title, "Shows the whole area on your map.", "chart");
        c.scene = scene;
        c.price = price;
    }

    private static void Charm(string title, string id, string text, string icon, TalismanType type, float amount, int price) {
        var t = Good<Talisman>("Talismen/" + title, id, title, text, icon);
        t.type = type;
        t.amount = amount;
        t.price = price;
    }

    private static void Dive() {
        const string path = "Assets/Data/Abilities/Dive - Core.asset";
        var dive = AssetDatabase.LoadAssetAtPath<CoreAbilityInfo>(path);
        if (dive == null) {
            dive = ScriptableObject.CreateInstance<CoreAbilityInfo>();
            AssetDatabase.CreateAsset(dive, path);
        }
        dive.ability = AbilityType.Dive;
        dive.displayName = "Light Dive";
        dive.description = "In the air, hold down and dash. Breaks cracked floors.";
        dive.icon = art["dive"];
        EditorUtility.SetDirty(dive);

        var so = new SerializedObject(AssetDatabase.LoadAssetAtPath<GameAssetDatabase>(Db));
        SerializedProperty core = so.FindProperty("coreAbilities");
        for (int i = 0; i < core.arraySize; i++) if (core.GetArrayElementAtIndex(i).objectReferenceValue == dive) return;
        core.arraySize++;
        core.GetArrayElementAtIndex(core.arraySize - 1).objectReferenceValue = dive;
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    private static void Register() {
        var so = new SerializedObject(AssetDatabase.LoadAssetAtPath<GameAssetDatabase>(Db));
        SerializedProperty goods = so.FindProperty("goods");
        foreach (Object good in made) {
            bool there = false;
            for (int i = 0; i < goods.arraySize; i++) there |= goods.GetArrayElementAtIndex(i).objectReferenceValue == good;
            if (there) continue;
            goods.arraySize++;
            goods.GetArrayElementAtIndex(goods.arraySize - 1).objectReferenceValue = good;
        }
        so.ApplyModifiedPropertiesWithoutUndo();
    }

    // Adds what is missing and leaves what is already on the shelf alone.
    private static void Stock(List<Object> shelf) {
        string back = UnityEngine.SceneManagement.SceneManager.GetActiveScene().path;
        var scene = EditorSceneManager.OpenScene("Assets/Scenes/Shop.unity");
        var so = new SerializedObject(Object.FindFirstObjectByType<Shop>());
        SerializedProperty stock = so.FindProperty("stock");
        foreach (Object good in shelf) {
            bool there = false;
            for (int i = 0; i < stock.arraySize; i++) there |= stock.GetArrayElementAtIndex(i).FindPropertyRelative("good").objectReferenceValue == good;
            if (there) continue;
            stock.arraySize++;
            SerializedProperty line = stock.GetArrayElementAtIndex(stock.arraySize - 1);
            line.FindPropertyRelative("good").objectReferenceValue = good;
            line.FindPropertyRelative("limit").intValue = 0;
        }
        so.ApplyModifiedPropertiesWithoutUndo();
        EditorSceneManager.SaveScene(scene);
        if (!string.IsNullOrEmpty(back)) EditorSceneManager.OpenScene(back);
    }
}
