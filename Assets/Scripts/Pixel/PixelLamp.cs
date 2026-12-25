using UnityEngine;
using UnityEngine.Rendering.Universal;

// In a pixel scene a lamp does not mix the colours of what stands in it. It lies over the dots as a soft glow instead.
// Whatever a script does to its lamp (stronger, redder, off) the glow does too, so no script has to know about it.
public class PixelLamp : MonoBehaviour {
    private const float Strength = 0.16f, Most = 0.34f;
    private static Sprite round;
    private static Material add;

    private Light2D lamp;
    private SpriteRenderer glow;

    public static void Over(Light2D lamp) {
        if (lamp.lightType == Light2D.LightType.Global || lamp.TryGetComponent(out PixelLamp _)) return;
        lamp.targetSortingLayers = System.Array.Empty<int>();
        // Only round lamps have a round glow; the others lit walls that are gone.
        if (lamp.lightType != Light2D.LightType.Point) return;
        lamp.gameObject.AddComponent<PixelLamp>().lamp = lamp;
    }

    private void Start() {
        if (round == null) round = Resources.Load<Sprite>("Pixel/Glow");
        // A shader that is only looked up by its name is left out of the finished game. The material carries it in.
        if (add == null) add = Resources.Load<Material>("Pixel/Light");
        glow = new GameObject("Glow").AddComponent<SpriteRenderer>();
        glow.transform.SetParent(transform, false);
        glow.sprite = round;
        glow.sharedMaterial = add;
        glow.sortingOrder = 3;
    }

    private void LateUpdate() {
        glow.enabled = lamp != null && lamp.enabled && lamp.intensity > 0.01f;
        if (!glow.enabled) return;
        Vector3 s = transform.lossyScale;
        float wide = lamp.pointLightOuterRadius * 2f / Mathf.Max(0.01f, round.bounds.size.x);
        glow.transform.localScale = new Vector3(wide, wide * (s.y == 0f ? 1f : Mathf.Abs(s.x / s.y)), 1f);
        glow.transform.rotation = Quaternion.identity;
        Color c = lamp.color * Mathf.Min(Most, lamp.intensity * Strength);
        c.a = 1f;
        glow.color = c;
    }
}
