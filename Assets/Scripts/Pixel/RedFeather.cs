using System.Collections.Generic;
using System.Globalization;
using UnityEngine;

// One red feather behind his head, for good. Only who has beaten the Swift wears it: it does nothing, and everybody who watches knows what it means.
public class RedFeather : MonoBehaviour {
    private const string Boss = "Swift";
    // R red, L light edge, D dark quill. The quill sits at the right end, behind his neck.
    private static readonly string[] Drawn = {
        "........................",
        "LL......................",
        "RRLLLLLLLL..............",
        ".RRRRRRRRRLLLL..........",
        "..RRRDDDDRRRRRLLL.......",
        "....RRRRRDDDDDRRRLRR....",
        "......RRRRRRRRDDDDDR....",
        ".........RRR..RRRRRDDDDD",
        ".............RRRRRRR....",
        "........................",
    };

    private static Dictionary<string, Vector2> places;
    private SpriteRenderer body, own;
    private Material plain;
    private Texture2D dots;
    private float sway, look;
    private bool worn;

    public static void On(SpriteRenderer body) { if (body.GetComponent<RedFeather>() == null) body.gameObject.AddComponent<RedFeather>().body = body; }

    private void Start() {
        if (places == null) {
            places = new Dictionary<string, Vector2>();
            foreach (string line in Resources.Load<TextAsset>("Pixel/Crown").text.Split('\n')) {
                string[] w = line.Trim().Split(' ');
                if (w.Length == 3) places[w[0]] = new Vector2(float.Parse(w[1], CultureInfo.InvariantCulture), float.Parse(w[2], CultureInfo.InvariantCulture)) / PixelWorld.DotsPerUnit;
            }
        }
        int wide = Drawn[0].Length, high = Drawn.Length;
        dots = new Texture2D(wide, high, TextureFormat.RGBA32, false) { filterMode = FilterMode.Point };
        for (int y = 0; y < high; y++)
            for (int x = 0; x < wide; x++) {
                char c = Drawn[high - 1 - y][x];
                dots.SetPixel(x, y, c == 'R' ? new Color32(214, 36, 48, 255) : c == 'L' ? new Color32(255, 122, 104, 255) : c == 'D' ? new Color32(74, 14, 30, 255) : new Color32(0, 0, 0, 0));
            }
        dots.Apply();
        own = new GameObject("Red feather").AddComponent<SpriteRenderer>();
        own.transform.SetParent(body.transform, false);
        // Turned about the quill. A picture made while playing needs a material of its own.
        own.sprite = Sprite.Create(dots, new Rect(0, 0, wide, high), new Vector2(1f, 0.2f), PixelWorld.DotsPerUnit);
        own.sharedMaterial = plain = new Material(PixelWorld.Plain);
        own.sortingLayerID = body.sortingLayerID;
        own.sortingOrder = body.sortingOrder;
        own.enabled = false;
    }

    private void OnDestroy() {
        if (plain != null) Destroy(plain);
        if (dots != null) Destroy(dots);
    }

    private void LateUpdate() {
        if ((look -= Time.unscaledDeltaTime) < 0f) {
            look = 0.5f;
            GameRunProfile run = GameManager.Instance != null ? GameManager.Instance.activeRun : null;
            worn = run != null && run.defeatedBosses.Contains(Boss);
        }
        if (!worn || body.sprite == null || !body.enabled || !places.TryGetValue(Plain(body.sprite.name), out Vector2 at)) { own.enabled = false; return; }
        own.enabled = true;
        // On a wall he looks the other way in the picture itself.
        bool turned = body.sprite.name.StartsWith("wall"), left = body.flipX != turned;
        float face = body.flipX ? -1f : 1f, side = left ? -1f : 1f, dot = 1f / PixelWorld.DotsPerUnit;
        own.flipX = left;
        own.transform.localPosition = new Vector3(at.x * face + (turned ? 5f : -1f) * dot * face, at.y - 6f * dot, -0.01f);
        // Turned in few steps: a feather that turns smoothly is not made of dots.
        sway += Time.deltaTime;
        own.transform.localRotation = Quaternion.Euler(0f, 0f, Mathf.Round(Mathf.Sin(sway * 5f) * 1.4f) * 9f * side);
    }

    // The place of his head is written down without the weapon: "run_3" for "run-lumen-spear_3".
    private static string Plain(string name) {
        int a = name.IndexOf('-'), b = name.LastIndexOf('_');
        return a < 0 || b < a ? name : name[..a] + name[b..];
    }
}
