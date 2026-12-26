using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// What a way out looks like: the room does not end, it runs on, and one sees the next region standing in its own light, with
// shafts of it reaching into the room. A stone raven watches the border. SceneTransition adds it, so no door can be forgotten.
// The rock over and under the way belongs to the picture of the region (Tools/art/pixel/world.py), the rest is doors.py.
public class DoorSign : MonoBehaviour {
    // The end of the room is this far from the left side of the pictures.
    private const float Outside = 24f, StripWidth = 38f, Highest = 16f;
    // The view is whole a little past the line that changes the scene.
    private const float Past = 1.5f;
    private const float WatcherAt = 9.5f, NameAt = 4.5f;
    // A lower way than this has no room for the raven, and one lower than that only for the small one.
    private const float RoomForWatcher = 7f, RoomForBig = 11.5f;

    // One material for each picture: when they share one, Unity draws some with another's texture.
    private static readonly Dictionary<string, Material> materials = new();

    private SpriteRenderer haze, eye, plate;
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
        "Town"        => new Color(1f, 0.68f, 0.35f),
        "Glass"       => new Color(0.77f, 0.86f, 0.42f),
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

    public void Build(string scene) {
        var box = GetComponent<Collider2D>();
        // A place that is left through a Throat has no windows: one walks out of it and is in the next.
        if (box == null || Art("View" + scene) == null || FindFirstObjectByType<Throat>() != null) return;
        tint = TintOf(scene);

        Passage(this, out float inner, out float inward, out float floor, out float roof, out bool down);
        float open = Mathf.Min(roof - floor, Highest);

        // Everything is drawn with the outside on the left; a door on the right is its mirror image.
        root = new GameObject("Way out").transform;
        root.SetParent(transform, false);
        root.position = down ? new Vector3(box.bounds.center.x, box.bounds.min.y, 0f) : new Vector3(inner - inward * Past, floor, 0f);
        Place = new Vector4(inner - inward * 7f, floor + open * 0.45f, 12f, Mathf.Max(6f, open * 0.8f));
        All.Add(this);
        Vector3 own = transform.lossyScale;
        root.localScale = new Vector3(inward / own.x, 1f / own.y, 1f);

        if (down) {
            // A shaft that falls into the next region: its light stands in it like water.
            haze = Picture("Rise", -11, Vector3.zero, new Vector2(box.bounds.size.x + 2f, 10f));
        }
        else {
            Picture("View" + scene, -11, new Vector3(-Outside, 0f), new Vector2(StripWidth, open));
            haze = Picture("Haze", 21, new Vector3(-Outside, 0f), new Vector2(StripWidth, open));
            if (open >= RoomForWatcher) {
                bool big = open >= RoomForBig;
                var at = new Vector3(WatcherAt, -0.1f);
                Picture((big ? "Watcher" : "WatcherLow") + gameObject.scene.name, -1, at, Vector2.zero);
                eye = Picture("Eye", 0, at + new Vector3(1.62f, 7.5f) * (big ? 1f : 0.66f), Vector2.zero);
            }
        }

        lamp = new GameObject("Light").AddComponent<Light2D>();
        lamp.transform.SetParent(root, false);
        lamp.transform.localPosition = new Vector3(down ? 0f : -1f, down ? 2f : open * 0.45f, 0f);
        lamp.lightType = Light2D.LightType.Point;
        lamp.color = Color.Lerp(tint, Color.white, 0.2f);
        lamp.pointLightInnerRadius = 2f;
        lamp.pointLightOuterRadius = 13f;

        // Not on a board: it only comes up when somebody is close enough to be asking.
        sign = new GameObject("Name").AddComponent<TextMeshPro>();
        sign.transform.SetParent(root, false);
        sign.transform.localScale = new Vector3(inward, 1f, 1f);
        sign.rectTransform.sizeDelta = new Vector2(12f, 1.4f);
        sign.transform.localPosition = down ? new Vector3(0f, 9f, 0f) : new Vector3(NameAt, Mathf.Min(open - 1.4f, 10.4f), 0f);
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
    public static void Passage(Component door, out float inner, out float inward, out float floor, out float roof, out bool down) {
        Bounds b = door.GetComponent<Collider2D>().bounds;
        inward = door.transform.position.x >= b.center.x ? 1f : -1f;
        inner = b.center.x + inward * b.extents.x;
        int ground = LayerMask.GetMask("Ground");
        var probe = new Vector2(inner + inward * 2f, b.center.y);
        RaycastHit2D under = Physics2D.Raycast(probe, Vector2.down, 12f, ground), up = Physics2D.Raycast(probe, Vector2.up, 30f, ground);
        floor = under ? under.point.y : b.min.y;
        roof = up ? up.point.y : floor + 16f;
        // Nothing to stand on and wider than high: he falls through this one.
        down = !under && b.size.x > b.size.y * 1.5f;
    }

    private static Sprite Art(string name) => Resources.Load<Sprite>("Door/" + name);

    // A size cuts the picture off instead of stretching it: the way is not always as high as the picture.
    private SpriteRenderer Picture(string name, int order, Vector3 at, Vector2 size) {
        var r = new GameObject(name).AddComponent<SpriteRenderer>();
        r.transform.SetParent(root, false);
        r.transform.localPosition = at;
        r.sprite = Art(name);
        if (size != Vector2.zero) { r.drawMode = SpriteDrawMode.Tiled; r.size = size; }
        if (!materials.TryGetValue(name, out Material own) || own == null) materials[name] = own = new Material(Shader.Find("Sprites/Default"));
        r.sharedMaterial = own;
        r.sortingOrder = order;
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
        Color c = Color.Lerp(tint, Color.white, 0.4f + arrival * near * 0.4f);
        c.a = Mathf.Lerp(0.6f, 0.85f, near) * breath + arrival * near * 0.15f;
        haze.color = c;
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
