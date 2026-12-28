using UnityEngine;

// What the eye keeps of something quick: its last pictures, fading behind it.
public class Afterimage : MonoBehaviour {
    private const float Lasts = 0.17f;
    private SpriteRenderer look;
    private Color colour;
    private float age;

    public static void Of(SpriteRenderer who, Color colour) {
        var g = new GameObject("Afterimage");
        g.transform.SetPositionAndRotation(who.transform.position, who.transform.rotation);
        g.transform.localScale = who.transform.lossyScale;
        var a = g.AddComponent<Afterimage>();
        a.look = g.AddComponent<SpriteRenderer>();
        a.look.sprite = who.sprite;
        a.look.sharedMaterial = who.sharedMaterial;
        a.look.sortingLayerID = who.sortingLayerID;
        a.look.sortingOrder = who.sortingOrder - 1;
        a.look.flipX = who.flipX;
        a.look.color = a.colour = colour;
    }

    private void Update() {
        age += Time.deltaTime;
        if (age >= Lasts) { Destroy(gameObject); return; }
        look.color = new Color(colour.r, colour.g, colour.b, colour.a * (1f - age / Lasts));
    }
}
