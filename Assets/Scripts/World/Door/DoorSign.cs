using TMPro;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// What a way out looks like: a stone arch, light in the colour of the region behind it, and that
// region's name. SceneTransition adds it, so every door in every scene has one and none can be
// forgotten. A bare gap in the wall told the player nothing.
public class DoorSign : MonoBehaviour {
    private const float MaxHeight = 6.2f;
    // Far enough in that the camera, which stops at the room's edge, shows the whole arch.
    private const float Inset = 3.4f;

    private SpriteRenderer shine, board;
    private Light2D lamp;
    private TextMeshPro sign;
    private Transform player;
    private Color tint;
    private float home;
    private Camera eye;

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
        if (box == null || arch == null || light == null) return;
        tint = TintOf(scene);

        // The trigger lies at the edge of the picture. The entrance beside it says which way is in.
        Bounds b = box.bounds;
        float inward = transform.position.x >= b.center.x ? 1f : -1f;
        var spot = new Vector2(b.center.x + inward * (b.extents.x + Inset), b.center.y);

        int ground = LayerMask.GetMask("Ground");
        RaycastHit2D down = Physics2D.Raycast(spot, Vector2.down, 12f, ground), up = Physics2D.Raycast(spot, Vector2.up, 12f, ground);
        float floor = down ? down.point.y : b.min.y;
        float height = Mathf.Min(MaxHeight, (up ? up.point.y : floor + 12f) - floor);
        float size = height / arch.bounds.size.y;

        var root = new GameObject("Door sign").transform;
        root.SetParent(transform, false);
        root.position = new Vector3(spot.x, floor + height * 0.5f, 0f);
        Vector3 own = transform.lossyScale;
        root.localScale = new Vector3(size / own.x, size / own.y, 1f);

        shine = Picture(root, light, -1);
        Picture(root, arch, 0);

        lamp = new GameObject("Light").AddComponent<Light2D>();
        lamp.transform.SetParent(root, false);
        lamp.lightType = Light2D.LightType.Point;
        lamp.color = Color.Lerp(tint, Color.white, 0.25f);
        lamp.pointLightInnerRadius = 1f;
        lamp.pointLightOuterRadius = 9f;

        sign = new GameObject("Name").AddComponent<TextMeshPro>();
        sign.transform.SetParent(transform, true);
        sign.transform.position = new Vector3(spot.x, floor + height + 0.9f, 0f);
        sign.transform.localScale = new Vector3(1f / own.x, 1f / own.y, 1f);
        sign.rectTransform.sizeDelta = new Vector2(14f, 2f);
        MapData map = MapData.Loaded;
        if (map != null && map.font != null) sign.font = map.font;
        sign.text = MapData.TitleOf(scene);
        sign.fontSize = 9f;
        sign.alignment = TextAlignmentOptions.Center;
        sign.sortingOrder = 60;
        home = spot.x;

        // A dark board behind the name, or it is lost in front of grass and bright sky.
        board = Picture(sign.transform, Sprite.Create(Texture2D.whiteTexture, new Rect(0f, 0f, 4f, 4f), new Vector2(0.5f, 0.5f), 4f), 59);
        board.color = new Color(0.02f, 0.02f, 0.04f, 0.8f);
        board.transform.localScale = new Vector3(sign.preferredWidth + 1f, 1.3f, 1f);
        Show(0.6f);
    }

    private static SpriteRenderer Picture(Transform root, Sprite sprite, int order) {
        var r = new GameObject(sprite.name).AddComponent<SpriteRenderer>();
        r.transform.SetParent(root, false);
        r.sprite = sprite;
        r.sortingOrder = order;
        return r;
    }

    // It brightens as he comes near, so it reads as a way through and not as scenery.
    private void Update() {
        if (sign == null) return;
        if (player == null) {
            GameObject p = GameObject.FindGameObjectWithTag("Player");
            if (p == null) return;
            player = p.transform;
        }
        KeepInView();
        Show(1f - Mathf.InverseLerp(4f, 16f, Vector2.Distance(player.position, shine.transform.position)));
    }

    // A long name over a door at the edge of the room would be cut in half by the screen.
    private void KeepInView() {
        // The scenes' camera is not tagged as the main one.
        if (eye == null) eye = Camera.main != null ? Camera.main : FindFirstObjectByType<Camera>();
        if (eye == null) return;
        Vector3 p = sign.transform.position;
        float depth = p.z - eye.transform.position.z, half = board.transform.localScale.x * 0.5f + 0.4f;
        float left = eye.ViewportToWorldPoint(new Vector3(0f, 0.5f, depth)).x, right = eye.ViewportToWorldPoint(new Vector3(1f, 0.5f, depth)).x;
        // Only while its door is in the picture: a name must never point at a door that is not there.
        p.x = home > left && home < right ? Mathf.Clamp(home, left + half, right - half) : home;
        sign.transform.position = p;
    }

    private void Show(float near) {
        float breath = 0.9f + 0.1f * Mathf.Sin(Time.time * 1.8f);
        shine.color = new Color(tint.r, tint.g, tint.b, Mathf.Lerp(0.5f, 0.9f, near) * breath);
        lamp.intensity = Mathf.Lerp(0.9f, 1.6f, near) * breath;
        Color c = Color.Lerp(tint, Color.white, 0.55f);
        c.a = Mathf.Lerp(0.65f, 1f, near);
        sign.color = c;
    }
}
