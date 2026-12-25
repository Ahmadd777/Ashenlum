using UnityEngine;
using UnityEngine.Rendering.Universal;

// The flame in the bowl of a hearth. It follows the light of the hearth, so it grows while the hearth is being lit
// and is simply there when a lit one is met again. The pictures are the fire he carries himself: it is his.
public class HearthFire : MonoBehaviour {
    private const float FramesPerSecond = 11f;
    // The bowl, measured from the middle of the picture of the hearth (Tools/art/practice/hearth.py).
    private static readonly Vector3 Bowl = new Vector3(-0.43f, -2.98f, 0f);
    // A big flame, and two small ones beside it that are never in step with it.
    private static readonly Vector3[] Tongues = { new Vector3(0f, 0f, 1.75f), new Vector3(-0.72f, 0.02f, 0.95f), new Vector3(0.66f, 0.03f, 1.1f) };

    private readonly SpriteRenderer[] flames = new SpriteRenderer[Tongues.Length];
    private Sprite[] frames;
    private Light2D glow;
    private float full;

    public static void Attach(SpriteRenderer stone, Light2D glow, float full) {
        var fire = new GameObject("Fire").AddComponent<HearthFire>();
        fire.transform.SetParent(stone.transform, false);
        fire.transform.localPosition = Bowl;
        fire.glow = glow;
        fire.full = Mathf.Max(0.01f, full);
        fire.frames = Resources.LoadAll<Sprite>("Player/Fire");
        System.Array.Sort(fire.frames, (a, b) => string.CompareOrdinal(a.name, b.name));
        // Fire is not lit by anything.
        var material = new Material(Shader.Find("Sprites/Default"));
        for (int i = 0; i < Tongues.Length; i++) {
            SpriteRenderer r = new GameObject("Flame").AddComponent<SpriteRenderer>();
            r.transform.SetParent(fire.transform, false);
            r.transform.localPosition = new Vector3(Tongues[i].x, Tongues[i].y, 0f);
            r.sharedMaterial = material;
            r.sortingLayerID = stone.sortingLayerID;
            r.sortingOrder = stone.sortingOrder;
            r.enabled = false;
            fire.flames[i] = r;
        }
    }

    private void LateUpdate() {
        float lit = glow == null || frames.Length == 0 ? 0f : Mathf.Clamp01(glow.intensity / full);
        for (int i = 0; i < flames.Length; i++) {
            flames[i].enabled = lit > 0.02f;
            if (!flames[i].enabled) continue;
            float beat = Time.time * FramesPerSecond * (1f + 0.13f * i) + i * 3.1f;
            flames[i].sprite = frames[(int)beat % frames.Length];
            flames[i].flipX = i == 1;
            float size = Tongues[i].z * Mathf.Sqrt(lit) * (1f + 0.06f * Mathf.Sin(Time.time * (3.1f + i) + i * 2f));
            flames[i].transform.localScale = new Vector3(size, size, 1f);
        }
    }
}
