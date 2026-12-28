using System.Collections.Generic;
using UnityEngine;

// Everything a single run knows about itself. The only object the save file has to describe,
// which is why ToSave and ApplySave live here and nowhere else.
[System.Serializable]
public class GameRunProfile {
    [Header("Current Progress")]
    public string currentArea = "Start";
    public string targetEntranceId = "";
    public bool isTransitioningScenes = false;
    public int maxHp = 100;
    public int currentHp = -1;

    // In-game time for this run, in seconds. Stops for loading and the pause menu
    // (GameManager.TickRunTimer), so speedruns are fair on any machine.
    public double runTime;
    public int swiftFalls;
    public float swiftBest;
    public List<Vector2> swiftFeathers = new();

    // Set by New Game only and never saved, so a loaded run never shows the start hints.
    [System.NonSerialized] public bool freshRun;

    // Where loading resumes. Separate from the checkpoint: dying always uses the checkpoint.
    public enum ResumeType { None, Checkpoint, Entrance }

    public ResumeType resumeType = ResumeType.None;
    public string     resumeScene;
    public string     resumeId;

    [Header("Checkpoint Status")]
    public HashSet<string> openedCheckpoints = new();
    public bool hasCheckpoint;
    public string checkpointScene;
    public string checkpointEntranceId;

    [Header("Inventory & Upgrades")]
    public int lumens = 0;

    public int     droppedLumens;
    public string  dropScene;
    public Vector2 dropPosition;

    public bool HasShade => droppedLumens > 0;

    public Dictionary<LumenBundle, int> bundles = new();

    public int BundleCount(LumenBundle bundle) =>
        bundle != null && bundles.TryGetValue(bundle, out int n) ? n : 0;

    public void AddBundle(LumenBundle bundle) {
        if (bundle == null) return;

        bundles[bundle] = BundleCount(bundle) + 1;
        Notification.Show(bundle.icon, bundle.DisplayName, bundle.description);
    }

    public bool ConsumeBundle(LumenBundle bundle) {
        int held = BundleCount(bundle);
        if (held <= 0) return false;

        if (held == 1) bundles.Remove(bundle);
        else           bundles[bundle] = held - 1;

        return true;
    }

    // Counted per shop, so shop stock and world drops never eat each other's supply.
    public Dictionary<string, int> shopSold = new();

    private static string ShopKey(string shopId, string goodId) => $"{shopId}|{goodId}";

    public int ShopSold(string shopId, string goodId) =>
        shopSold.TryGetValue(ShopKey(shopId, goodId), out int n) ? n : 0;

    public void RecordShopSale(string shopId, string goodId) {
        string key = ShopKey(shopId, goodId);
        shopSold[key] = (shopSold.TryGetValue(key, out int n) ? n : 0) + 1;
    }

    public const int TalismanSlots = 2;
    // Bought on top of the first two.
    public int extraTalismanSlots;

    public void AddTalismanSlot(TalismanSlot slot) {
        extraTalismanSlots++;
        System.Array.Resize(ref equippedTalismans, TalismanSlots + extraTalismanSlots);
        Notification.Show(slot.icon, slot.DisplayName, slot.description);
    }

    // WEAPONS. Nothing equipped means the blade he starts with.
    public List<Weapon> ownedWeapons = new();
    public Weapon equippedWeapon;

    public bool OwnsWeapon(Weapon w) => w != null && ownedWeapons.Contains(w);

    // Straight into the hand: something this dear should be felt at once.
    public void AddWeapon(Weapon w) {
        if (w == null || ownedWeapons.Contains(w)) return;

        ownedWeapons.Add(w);
        equippedWeapon = w;
        Notification.Show(w.icon, w.DisplayName, w.description);
    }

    // The blade, then each bought weapon, then the blade again.
    public void NextWeapon() {
        int i = equippedWeapon == null ? -1 : ownedWeapons.IndexOf(equippedWeapon);
        equippedWeapon = i + 1 < ownedWeapons.Count ? ownedWeapons[i + 1] : null;
    }

    // Last Light is spent until the next rest.
    public bool lastLightSpent;

    public int strengthLevel = 0;

    public void AddStrength(StrengthUpgrade upgrade) {
        strengthLevel++;

        if (upgrade != null)
            Notification.Show(upgrade.icon, upgrade.DisplayName, upgrade.description);
    }

    public List<Talisman> ownedTalismans = new();
    public Talisman[] equippedTalismans = new Talisman[TalismanSlots];

    public bool Owns(Talisman t) => t != null && ownedTalismans.Contains(t);

    // The notice lives here, not at the call site: shop, reward and cheat menu all arrive
    // through this one door, and ApplySave deliberately does not.
    public void AddTalisman(Talisman t) {
        if (t == null || ownedTalismans.Contains(t)) return;

        ownedTalismans.Add(t);
        Notification.Show(t.icon, t.DisplayName, t.description);
    }

    public bool IsEquipped(Talisman t) =>
        t != null && System.Array.IndexOf(equippedTalismans, t) >= 0;

    public bool Equip(Talisman t) {
        if (!Owns(t) || IsEquipped(t)) return false;

        for (int i = 0; i < equippedTalismans.Length; i++) {
            if (equippedTalismans[i] != null) continue;
            equippedTalismans[i] = t;
            return true;
        }
        return false;
    }

    public void Unequip(Talisman t) {
        for (int i = 0; i < equippedTalismans.Length; i++)
            if (equippedTalismans[i] == t) equippedTalismans[i] = null;
    }
    public int bonusMaxHp => Mathf.RoundToInt(Sum(TalismanType.MaxHealth));
    public float bonusHealPercent => Sum(TalismanType.BurstHeal);
    public int bonusDashes => Mathf.RoundToInt(Sum(TalismanType.Dash));

    // Zero when it is not worn, so it doubles as the question "is it on?".
    public float Worn(TalismanType type) => Sum(type);

    private float Sum(TalismanType type) {
        float total = 0f;
        foreach (Talisman t in equippedTalismans)
            if (t != null && t.type == type) total += t.amount;
        return total;
    }

    public List<ActiveAbility> ownedAbilities = new();
    public ActiveAbility equippedAbility;

    public bool OwnsAbility(ActiveAbility a) => a != null && ownedAbilities.Contains(a);

    public void AddAbility(ActiveAbility a) {
        if (a != null && !ownedAbilities.Contains(a)) ownedAbilities.Add(a);
    }

    public bool EquipAbility(ActiveAbility a) {
        if (!OwnsAbility(a)) return false;

        equippedAbility = a;
        return true;
    }

    public void UnequipAbility() => equippedAbility = null;

    [Header("Ability Unlocks")]
    public bool isDashUnlocked = false;
    public bool isDoubleJumpUnlocked = false;
    public bool isWallJumpUnlocked = false;
    public bool isDiveUnlocked = false;
    public bool isGlideUnlocked = false;
    public bool isLanternUnlocked = false;


    public bool IsAbilityUnlocked(AbilityType ability) {
        switch (ability) {
            case AbilityType.Dash:       return isDashUnlocked;
            case AbilityType.DoubleJump: return isDoubleJumpUnlocked;
            case AbilityType.WallJump:   return isWallJumpUnlocked;
            case AbilityType.Dive:       return isDiveUnlocked;
            case AbilityType.Glide:      return isGlideUnlocked;
            case AbilityType.Lantern:    return isLanternUnlocked;
            default:                     return false;
        }
    }

    public void SetAbilityUnlocked(AbilityType ability, bool value) {
        switch (ability) {
            case AbilityType.Dash:       isDashUnlocked       = value; break;
            case AbilityType.DoubleJump: isDoubleJumpUnlocked = value; break;
            case AbilityType.WallJump:   isWallJumpUnlocked   = value; break;
            case AbilityType.Dive:       isDiveUnlocked       = value; break;
            case AbilityType.Glide:      isGlideUnlocked      = value; break;
            case AbilityType.Lantern:    isLanternUnlocked    = value; break;
        }
    }

    // SAVING

    public RunSave ToSave() {
        RunSave save = new RunSave {
            currentArea          = currentArea,
            targetEntranceId     = targetEntranceId,
            resumeType           = (int)resumeType,
            resumeScene          = resumeScene,
            resumeId             = resumeId,
            maxHp                = maxHp,
            currentHp            = currentHp,
            hasCheckpoint        = hasCheckpoint,
            checkpointScene      = checkpointScene,
            checkpointEntranceId = checkpointEntranceId,
            lumens               = lumens,
            strengthLevel        = strengthLevel,
            extraTalismanSlots   = extraTalismanSlots,
            equippedWeapon       = equippedWeapon != null ? equippedWeapon.Id : "",
            lastLightSpent       = lastLightSpent,
            equippedAbility      = equippedAbility != null ? equippedAbility.Id : "",
            isDashUnlocked       = isDashUnlocked,
            isDoubleJumpUnlocked = isDoubleJumpUnlocked,
            isWallJumpUnlocked   = isWallJumpUnlocked,
            isDiveUnlocked       = isDiveUnlocked,
            isGlideUnlocked      = isGlideUnlocked,
            isLanternUnlocked    = isLanternUnlocked,
            droppedLumens        = droppedLumens,
            dropScene            = dropScene,
            dropPosition         = dropPosition,
            runTime              = runTime,
            swiftFalls           = swiftFalls,
            swiftBest            = swiftBest
        };

        save.openedCheckpoints.AddRange(openedCheckpoints);
        save.seenEvents.AddRange(seenEvents);
        save.swiftFeathers.AddRange(swiftFeathers);
        save.defeatedBosses.AddRange(defeatedBosses);
        save.brokenWalls.AddRange(brokenWalls);
        save.permanentRemoved.AddRange(permanentRemoved);
        save.visitedRooms.AddRange(visitedRooms);
        save.ownedAreaMaps.AddRange(ownedAreaMaps);

        foreach (Weapon w in ownedWeapons)
            if (w != null) save.ownedWeapons.Add(w.Id);

        foreach (Talisman t in ownedTalismans)
            if (t != null) save.ownedTalismans.Add(t.Id);

        foreach (Talisman t in equippedTalismans)
            save.equippedTalismans.Add(t != null ? t.Id : "");

        foreach (var pair in bundles) {
            if (pair.Key == null) continue;
            save.bundleIds.Add(pair.Key.Id);
            save.bundleCounts.Add(pair.Value);
        }

        foreach (var pair in shopSold) {
            save.shopSoldKeys.Add(pair.Key);
            save.shopSoldCounts.Add(pair.Value);
        }

        foreach (ActiveAbility a in ownedAbilities)
            if (a != null) save.ownedAbilities.Add(a.Id);

        return save;
    }

    public static string Heir(string scene) => scene switch { "Start" => "Town", "Right" => "Glass", "Mire" => "Street", "CinderWorks" => "Engine", "Spires" => "Sky", "DimArchive" => "Book", "Ascent" => "Bones", _ => scene };
    private static string FirstRest(string scene) => scene switch { "Town" => "town_checkpoint", "Glass" => "glass_chest", "Engine" => "engine_gate", "Sky" => "spires_checkpoint", "Book" => "archive_checkpoint", "Bones" => "bones_tail", _ => "street_rest" };

    public void ApplySave(RunSave save, GameAssetDatabase db) {
        if (save == null) return;

        currentArea          = save.currentArea;
        targetEntranceId     = save.targetEntranceId;
        resumeType           = (ResumeType)save.resumeType;
        resumeScene          = save.resumeScene;
        resumeId             = save.resumeId;
        maxHp                = save.maxHp;
        currentHp            = save.currentHp;
        hasCheckpoint        = save.hasCheckpoint;
        checkpointScene      = save.checkpointScene;
        checkpointEntranceId = save.checkpointEntranceId;
        lumens               = save.lumens;
        strengthLevel        = save.strengthLevel;
        extraTalismanSlots   = save.extraTalismanSlots;
        lastLightSpent       = save.lastLightSpent;
        isDashUnlocked       = save.isDashUnlocked;
        isDoubleJumpUnlocked = save.isDoubleJumpUnlocked;
        isWallJumpUnlocked   = save.isWallJumpUnlocked;
        isDiveUnlocked       = save.isDiveUnlocked;
        isGlideUnlocked      = save.isGlideUnlocked;
        isLanternUnlocked    = save.isLanternUnlocked;
        // Some of the first places were built again from nothing. Whoever saved in one of them wakes at the first hearth of its heir.
        currentArea = Heir(currentArea);
        if (Heir(resumeScene) != resumeScene) { resumeScene = Heir(resumeScene); resumeType = ResumeType.Checkpoint; resumeId = FirstRest(resumeScene); }
        if (Heir(checkpointScene) != checkpointScene) { checkpointScene = Heir(checkpointScene); checkpointEntranceId = FirstRest(checkpointScene); hasCheckpoint = true; }
        if (resumeType == ResumeType.Checkpoint && !hasCheckpoint) { checkpointScene = resumeScene; checkpointEntranceId = resumeId; hasCheckpoint = true; }
        droppedLumens        = save.droppedLumens;
        dropScene            = save.dropScene;
        dropPosition         = save.dropPosition;
        // The spot where he fell is gone with the place, so what lay there is his again.
        if (Heir(dropScene) != dropScene) { lumens += droppedLumens; droppedLumens = 0; dropScene = ""; }
        runTime              = save.runTime;
        swiftFalls           = save.swiftFalls;
        swiftBest            = save.swiftBest;
        swiftFeathers        = save.swiftFeathers != null ? new List<Vector2>(save.swiftFeathers) : new List<Vector2>();

        openedCheckpoints = new HashSet<string>(save.openedCheckpoints);
        seenEvents        = new HashSet<string>(save.seenEvents);
        defeatedBosses    = new HashSet<string>(save.defeatedBosses);
        brokenWalls       = new HashSet<string>(save.brokenWalls);
        permanentRemoved  = new HashSet<string>(save.permanentRemoved);
        temporaryRemoved  = new HashSet<string>();
        visitedRooms      = new HashSet<string>(save.visitedRooms);
        ownedAreaMaps     = new HashSet<string>();
        foreach (string area in save.ownedAreaMaps) ownedAreaMaps.Add(Heir(area));

        ownedTalismans = new List<Talisman>();
        equippedTalismans = new Talisman[TalismanSlots + extraTalismanSlots];
        ownedWeapons = new List<Weapon>();
        equippedWeapon = null;
        bundles = new Dictionary<LumenBundle, int>();
        ownedAbilities = new List<ActiveAbility>();
        equippedAbility = null;

        if (db == null) return;

        foreach (string id in save.ownedTalismans) {
            Talisman t = db.FindGood<Talisman>(id);
            if (t != null) ownedTalismans.Add(t);
        }

        foreach (string id in save.ownedWeapons) {
            Weapon w = db.FindGood<Weapon>(id);
            if (w != null) ownedWeapons.Add(w);
        }
        equippedWeapon = db.FindGood<Weapon>(save.equippedWeapon);

        for (int i = 0; i < equippedTalismans.Length && i < save.equippedTalismans.Count; i++)
            equippedTalismans[i] = db.FindGood<Talisman>(save.equippedTalismans[i]);

        shopSold = new Dictionary<string, int>();
        for (int i = 0; i < save.shopSoldKeys.Count && i < save.shopSoldCounts.Count; i++)
            if (save.shopSoldCounts[i] > 0) shopSold[save.shopSoldKeys[i]] = save.shopSoldCounts[i];

        for (int i = 0; i < save.bundleIds.Count && i < save.bundleCounts.Count; i++) {
            LumenBundle bundle = db.FindGood<LumenBundle>(save.bundleIds[i]);
            if (bundle != null && save.bundleCounts[i] > 0) bundles[bundle] = save.bundleCounts[i];
        }

        foreach (string id in save.ownedAbilities) {
            ActiveAbility a = db.FindAbility(id);
            if (a != null) ownedAbilities.Add(a);
        }

        equippedAbility = db.FindAbility(save.equippedAbility);
    }

    [Header("World State")]
    public HashSet<string> seenEvents = new();
    public HashSet<string> defeatedBosses = new();
    public HashSet<string> brokenWalls = new();
    public HashSet<string> temporaryRemoved = new();
    public HashSet<string> permanentRemoved = new();

    [Header("Map")]
    public HashSet<string> visitedRooms = new();
    // Scene names of the areas whose chart was bought.
    public HashSet<string> ownedAreaMaps = new();
}