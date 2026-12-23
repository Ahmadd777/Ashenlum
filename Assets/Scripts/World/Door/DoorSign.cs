using TMPro;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.Tilemaps;

// What a way out looks like: a great stone gate, light in the colour of the region behind it, and
// that region's name over the arch. SceneTransition adds it, so every door in every scene has one
// and none can be forgotten.
public class DoorSign : MonoBehaviour {
    // In the picture's own units: its feet stand on the floor, and the name goes on its board.
    private const float Tall = 13f, Inset = 5.9f, BoardHeight = 9.48f, BoardWidth = 6.7f;

    // Ragged edges hang this far below the roof of a passage, and must not show in the arch.
    private const float Edge = 1.3f;
    // What the light stands in front of: the opening is deep, whatever is behind it.
    private static readonly Color Deep = new Color(0.03f, 0.035f, 0.06f, 1f);

    private SpriteRenderer shine, shineAbove;
    private Light2D lamp;
    private TextMeshPro sign;
    private Transform player;
    private Color tint;

    public static Color TintOf(string scene) => scene switch {
        "Start"       => new Color(0.62f, 0.72f, 1f),
        "Right"       => new Color(0.62f, 0.95f, 0.42f),
        "Mire"        => new Color(0.3f, 0.9f, 0.75f),
        "CinderWorks" => new Color(1f, 0.55f, 0.22f),
        "Finish"      => new Color(1f, 0.85f, 0.45f),
        _             => Color.white,
    };

    public void Build(string scene) {
        var box = GetComponent<Collider2D>();
        var arch = Resources.Load<Sprite>("Door/DoorArch");
        var light = Resources.Load<Sprite>("Door/DoorLight");
        var deep = Resources.Load<Sprite>("Door/DoorDeep");
        if (box == null || arch == null || light == null || deep == null) return;
        tint = TintOf(scene);

        // The trigger lies at the edge of the picture. The entrance beside it says which way is in.
        Bounds b = box.bounds;
        float inward = transform.position.x >= b.center.x ? 1f : -1f, inner = b.center.x + inward * b.extents.x;

        int ground = LayerMask.GetMask("Ground");
        var probe = new Vector2(inner + inward * 2f, b.center.y);
        RaycastHit2D down = Physics2D.Raycast(probe, Vector2.down, 12f, ground), up = Physics2D.Raycast(probe, Vector2.up, 30f, ground);
        float floor = down ? down.point.y : b.min.y, roof = up ? up.point.y : floor + 30f;

        // Where the passage is lower than the gate, the gate is cut into the rock above it. It may
        // use most of that rock, but never reach the floor of the room on top.
        float size = Mathf.Clamp((roof + RockAbove(probe.x, roof) * 0.7f - floor) / Tall, 0.45f, 1f);

        var root = new GameObject("Door sign").transform;
        root.SetParent(transform, false);
        root.position = new Vector3(inner + inward * Inset * size, floor, 0f);
        Vector3 own = transform.lossyScale;
        root.localScale = new Vector3(size / own.x, size / own.y, 1f);

        // Behind the player, who walks through it.
        var middle = new Vector3(0f, Tall * 0.5f, 0f);
        Picture(root, deep, -2, middle).color = Deep;
        shine = Picture(root, light, -1, middle);
        Picture(root, arch, 0, middle);

        // The part above the passage is drawn a second time over the rock.
        float open = (roof - floor) / size;
        if (open < Tall - 0.1f) {
            OverRock(root, deep, open - Edge / size, 12).color = Deep;
            shineAbove = OverRock(root, light, open - Edge / size, 13);
            OverRock(root, arch, open - Edge / size, 14);
        }

        lamp = new GameObject("Light").AddComponent<Light2D>();
        lamp.transform.SetParent(root, false);
        lamp.transform.localPosition = new Vector3(0f, 5f, 0f);
        lamp.lightType = Light2D.LightType.Point;
        lamp.color = Color.Lerp(tint, Color.white, 0.25f);
        lamp.pointLightInnerRadius = 2f;
        lamp.pointLightOuterRadius = 15f * size;

        sign = new GameObject("Name").AddComponent<TextMeshPro>();
        sign.transform.SetParent(root, false);
        sign.rectTransform.sizeDelta = new Vector2(BoardWidth, 0.8f);
        sign.transform.localPosition = new Vector3(0f, BoardHeight, 0f);
        MapData map = MapData.Loaded;
        if (map != null && map.font != null) sign.font = map.font;
        sign.text = MapData.TitleOf(scene);
        sign.enableAutoSizing = true;
        sign.fontSizeMin = 3f;
        sign.fontSizeMax = 7f;
        sign.textWrappingMode = TextWrappingModes.NoWrap;
        sign.alignment = TextAlignmentOptions.Center;
        sign.sortingOrder = 60;
        Show(0f, 0f);
    }

    // Tiles, not colliders: from inside, an outline collider does not know it is rock.
    private static float RockAbove(float x, float roof) {
        int ground = LayerMask.NameToLayer("Ground");
        float thick = 0f;
        foreach (Tilemap map in FindObjectsByType<Tilemap>(FindObjectsSortMode.None)) {
            if (map.gameObject.layer != ground) continue;
            float n = 0f;
            while (n < Tall && map.HasTile(map.WorldToCell(new Vector3(x, roof + n + 0.5f, 0f)))) n++;
            thick = Mathf.Max(thick, n);
        }
        return thick;
    }

    private static SpriteRenderer Picture(Transform root, Sprite sprite, int order, Vector3 at) {
        var r = new GameObject(sprite.name).AddComponent<SpriteRenderer>();
        r.transform.SetParent(root, false);
        r.transform.localPosition = at;
        r.sprite = sprite;
        r.sortingOrder = order;
        return r;
    }

    private static SpriteRenderer OverRock(Transform root, Sprite whole, float from, int order) {
        float unit = whole.texture.height / Tall, cut = Mathf.Clamp(from, 0f, Tall) * unit;
        var part = Sprite.Create(whole.texture, new Rect(0f, cut, whole.texture.width, whole.texture.height - cut), new Vector2(0.5f, 0f), unit);
        part.name = whole.name + " over the rock";
        return Picture(root, part, order, new Vector3(0f, cut / unit, 0f));
    }

    // It brightens as he comes near, and burns brightest in the moment he has just stepped out of it.
    private void Update() {
        if (sign == null) return;
        if (player == null) {
            GameObject p = GameObject.FindGameObjectWithTag("Player");
            if (p == null) return;
            player = p.transform;
        }
        float near = 1f - Mathf.InverseLerp(5f, 20f, Vector2.Distance(player.position, shine.transform.position));
        Show(near, near * Mathf.Clamp01(1f - Time.timeSinceLevelLoad / 3f));
    }

    private void Show(float near, float arrival) {
        float breath = 0.9f + 0.1f * Mathf.Sin(Time.time * 1.8f);
        shine.color = new Color(tint.r, tint.g, tint.b, Mathf.Lerp(0.5f, 0.9f, near) * breath);
        if (shineAbove != null) shineAbove.color = shine.color;
        lamp.intensity = Mathf.Lerp(0.8f, 1.1f, near) * breath + arrival * 0.9f;
        Color c = Color.Lerp(tint, Color.white, 0.55f);
        c.a = Mathf.Lerp(0.75f, 1f, near);
        sign.color = c;
    }
}
