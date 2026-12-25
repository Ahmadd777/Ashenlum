using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// What a way out looks like: the room does not end, it runs on into the light of the next region,
// with that region's shapes standing in it. Ragged rock closes over the top and the bottom, and a
// stone bird watches the border. SceneTransition adds it, so no door in any scene can be forgotten.
public class DoorSign : MonoBehaviour {
    // The strips are drawn 50 pixels to a unit, with the end of the room this far from their left side.
    private const float Outside = 24f, StripWidth = 38f;
    // The light is whole a little past the line that changes the scene.
    private const float Past = 1.5f;
    private const float WatcherAt = 9.5f, WatcherTall = 9f, NameAt = 4.5f;
    // A lower way than this has no room for the bird.
    private const float RoomForWatcher = 7f;

    // One material for each picture: when they share one, Unity draws some with another's texture.
    private static readonly Dictionary<string, Material> materials = new();

    private SpriteRenderer shine, glare, eye, plate;
    private Light2D lamp;
    private TextMeshPro sign, shadow;
    private Transform player, root;
    private Color tint;

    // The ink leaves these alone: a way out is the one light that is always seen from far away.
    public static readonly List<DoorSign> All = new();
    public Color Tint => tint;
    public Vector4 Place { get; private set; }

    private void OnDestroy() => All.Remove(this);

    public static Color TintOf(string scene) => scene switch {
        "Emberfall"   => new Color(1f, 0.78f, 0.5f),
        "Start"       => new Color(0.62f, 0.72f, 1f),
        "Right"       => new Color(0.62f, 0.95f, 0.42f),
        "Mire"        => new Color(0.3f, 0.9f, 0.75f),
        "CinderWorks" => new Color(1f, 0.55f, 0.22f),
        "Spires"      => new Color(0.56f, 0.91f, 1f),
        "DimArchive"  => new Color(0.62f, 0.58f, 1f),
        "MirrorLake"  => new Color(0.8f, 0.97f, 0.98f),
        "Ascent"      => new Color(1f, 0.74f, 0.36f),
        "Finish"      => new Color(1f, 0.85f, 0.45f),
        _             => Color.white,
    };

    // The bird is cut from the rock of the room it stands in.
    private static Color StoneOf(string scene) => scene switch {
        "Emberfall"   => new Color(0.6f, 0.5f, 0.46f),
        "Start"       => new Color(0.42f, 0.44f, 0.54f),
        "Right"       => new Color(0.4f, 0.52f, 0.4f),
        "Mire"        => new Color(0.5f, 0.6f, 0.85f),
        "CinderWorks" => new Color(0.72f, 0.56f, 0.5f),
        "Spires"      => new Color(0.66f, 0.74f, 0.82f),
        "DimArchive"  => new Color(0.46f, 0.45f, 0.62f),
        "MirrorLake"  => new Color(0.6f, 0.72f, 0.78f),
        "Ascent"      => new Color(0.74f, 0.6f, 0.46f),
        "Finish"      => new Color(0.8f, 0.68f, 0.5f),
        _             => Color.gray,
    };

    public void Build(string scene) {
        var box = GetComponent<Collider2D>();
        if (box == null || Art("Light") == null) return;
        tint = TintOf(scene);

        Passage(this, out float inner, out float inward, out float floor, out float roof);
        float open = Mathf.Min(roof - floor, 16f);

        // Everything is drawn with the outside on the left; a door on the right is its mirror image.
        root = new GameObject("Way out").transform;
        root.SetParent(transform, false);
        root.position = new Vector3(inner - inward * Past, floor, 0f);
        Place = new Vector4(inner - inward * 7f, floor + open * 0.45f, 12f, Mathf.Max(6f, open * 0.8f));
        All.Add(this);
        Vector3 own = transform.lossyScale;
        root.localScale = new Vector3(inward / own.x, 1f / own.y, 1f);

        float middle = StripWidth * 0.5f - Outside;
        shine = Picture("Light", -3, new Vector3(middle, open * 0.5f + 0.25f), new Vector3(1f, (open + 0.5f) / 16f, 1f), Color.white);
        Color far = tint * 0.34f;
        far.a = 0.75f;
        glare = Picture("Glare", 21, new Vector3(middle, open * 0.5f), new Vector3(1f, (open - 0.1f) / 0.32f, 1f), Color.white);
        float grown = Mathf.Min(1f, open / 11f);
        Picture("Far" + scene, 22, new Vector3(-9f, 7f * grown), Vector3.one * grown, far);

        // The picture stops where the room does. Black rock hides that, over and under the way.
        // Where two ways lie one above the other, neither may bury the other.
        float over = 30f, under = 30f;
        foreach (SceneTransition other in FindObjectsByType<SceneTransition>(FindObjectsSortMode.None)) {
            if (other.gameObject == gameObject) continue;
            Passage(other, out float x, out _, out float low, out float high);
            if (Mathf.Abs(x - inner) > StripWidth) continue;
            if (low >= roof) over = Mathf.Min(over, low - roof);
            if (high <= floor) under = Mathf.Min(under, floor - high);
        }
        // Nor any other room that happens to lie over or under it.
        MapData.Area area = MapData.Loaded != null ? MapData.Loaded.Find(gameObject.scene.name) : null;
        bool Rock(float y) {
            for (float x = 0.5f; x < StripWidth; x += 1f)
                if (area.RoomAt(new Vector2(root.position.x + inward * (x - Outside), y)) >= 0) return false;
            return true;
        }
        if (area != null) {
            for (float d = 1.5f; d < over; d++) if (!Rock(roof + d)) over = d - 1f;
            for (float d = 1.5f; d < under; d++) if (!Rock(floor - d)) under = d - 1f;
        }
        Picture("Shade", 12, new Vector3(middle, open + over * 0.5f), new Vector3(1f, over / 0.32f, 1f), Color.white);
        under = Mathf.Max(under - 0.15f, 0.1f);
        Picture("Shade", 12, new Vector3(middle, -under * 0.5f - 0.15f), new Vector3(1f, under / 0.32f, 1f), Color.white);
        float heavy = Mathf.Clamp(open / 12f, 0.35f, 1f);
        Picture("Lip", 30, new Vector3(middle, open + 0.1f - 2f * heavy), new Vector3(1f, heavy, 1f), Color.white);
        SpriteRenderer sill = Picture("Sill", 30, new Vector3(middle, 0.1f), Vector3.one, Color.white);
        sill.flipY = true;

        if (open >= RoomForWatcher) {
            float size = Mathf.Min(1f, open * 0.8f / WatcherTall);
            var at = new Vector3(WatcherAt, WatcherTall * 0.5f * size - 0.15f);
            SpriteRenderer watcher = Picture("Watcher", -1, at, Vector3.one * size, StoneOf(gameObject.scene.name));
            // This one belongs to the room, so the room's lamps light it.
            watcher.sharedMaterial = new Material(Shader.Find("Universal Render Pipeline/2D/Sprite-Lit-Default"));
            eye = Picture("Eye", -1, at + Vector3.back * 0.01f, Vector3.one * size, tint);
        }

        lamp = new GameObject("Light").AddComponent<Light2D>();
        lamp.transform.SetParent(root, false);
        lamp.transform.localPosition = new Vector3(-1f, open * 0.45f, 0f);
        lamp.lightType = Light2D.LightType.Point;
        lamp.color = Color.Lerp(tint, Color.white, 0.2f);
        lamp.pointLightInnerRadius = 2f;
        lamp.pointLightOuterRadius = 13f;

        // Not on a board: it only comes up when somebody is close enough to be asking.
        sign = new GameObject("Name").AddComponent<TextMeshPro>();
        sign.transform.SetParent(root, false);
        sign.transform.localScale = new Vector3(inward, 1f, 1f);
        sign.rectTransform.sizeDelta = new Vector2(12f, 1.4f);
        sign.transform.localPosition = new Vector3(NameAt, Mathf.Min(open - 1.4f, 10.4f), 0f);
        MapData map = MapData.Loaded;
        if (map != null && map.font != null) sign.font = map.font;
        sign.text = MapData.TitleOf(scene);
        sign.fontSize = 8f;
        sign.characterSpacing = 6f;
        sign.textWrappingMode = TextWrappingModes.NoWrap;
        sign.alignment = TextAlignmentOptions.Center;
        sign.sortingOrder = 60;
        // It has to be read against the light as well as against the dark.
        shadow = Instantiate(sign, root);
        shadow.name = "Name shadow";
        shadow.transform.localPosition = sign.transform.localPosition + new Vector3(0.09f * inward, -0.09f, 0f);
        shadow.sortingOrder = 59;
        WorldWords.LiftOverInk(sign.gameObject);
        WorldWords.LiftOverInk(shadow.gameObject);
        sign.ForceMeshUpdate();
        plate = WorldWords.Plate(sign.transform, 58);
        WorldWords.Fit(plate, sign.textBounds.center, (Vector2)sign.textBounds.size + new Vector2(3.4f, 2.4f));
        Show(0f, 0f);
    }

    // The trigger lies at the edge of the picture. The entrance beside it says which way is in.
    private static void Passage(Component door, out float inner, out float inward, out float floor, out float roof) {
        Bounds b = door.GetComponent<Collider2D>().bounds;
        inward = door.transform.position.x >= b.center.x ? 1f : -1f;
        inner = b.center.x + inward * b.extents.x;
        int ground = LayerMask.GetMask("Ground");
        var probe = new Vector2(inner + inward * 2f, b.center.y);
        RaycastHit2D down = Physics2D.Raycast(probe, Vector2.down, 12f, ground), up = Physics2D.Raycast(probe, Vector2.up, 30f, ground);
        floor = down ? down.point.y : b.min.y;
        roof = up ? up.point.y : floor + 16f;
    }

    private static Sprite Art(string name) => Resources.Load<Sprite>("Door/Door" + name);

    private SpriteRenderer Picture(string name, int order, Vector3 at, Vector3 scale, Color color) {
        var r = new GameObject(name).AddComponent<SpriteRenderer>();
        r.transform.SetParent(root, false);
        r.transform.localPosition = at;
        r.transform.localScale = scale;
        r.sprite = Art(name);
        if (!materials.TryGetValue(name, out Material own) || own == null) materials[name] = own = new Material(Shader.Find("Sprites/Default"));
        r.sharedMaterial = own;
        r.sortingOrder = order;
        r.color = color;
        return r;
    }

    // It brightens as he comes near, and burns brightest in the moment he has just stepped out of it.
    private void Update() {
        if (sign == null) return;
        if (player == null) {
            GameObject p = GameObject.FindGameObjectWithTag("Player");
            if (p == null) return;
            player = p.transform;
        }
        float near = 1f - Mathf.InverseLerp(13f, 22f, Vector2.Distance(player.position, root.position));
        Show(near, Mathf.Clamp01(1f - Time.timeSinceLevelLoad / 3f));
    }

    private void Show(float near, float arrival) {
        float breath = 0.94f + 0.06f * Mathf.Sin(Time.time * 1.4f);
        Color c = Color.Lerp(tint, Color.white, 0.12f + arrival * near * 0.4f);
        c.a = Mathf.Lerp(0.6f, 0.78f, near) * breath;
        shine.color = c;
        // A shade darker than the light itself, or the bloom eats the shapes standing in it.
        glare.color = new Color(c.r * 0.7f, c.g * 0.7f, c.b * 0.7f, 1f);
        lamp.intensity = Mathf.Lerp(0.5f, 0.8f, near) * breath + arrival * near * 0.8f;
        if (eye != null) eye.color = new Color(tint.r, tint.g, tint.b, Mathf.Lerp(0.35f, 1f, near) * breath);
        c = Color.Lerp(tint, Color.white, 0.8f);
        // Quiet while the card is still telling him where he has arrived.
        c.a = near * (1f - arrival);
        sign.color = c;
        plate.color = new Color(0.008f, 0.008f, 0.012f, c.a * 0.8f);
        shadow.color = new Color(tint.r * 0.1f, tint.g * 0.1f, tint.b * 0.1f, c.a * 0.85f);
    }
}
