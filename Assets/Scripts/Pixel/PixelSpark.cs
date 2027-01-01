using UnityEngine;

// The light of a blow that landed, in dots. Four pictures, then gone.
public class PixelSpark : MonoBehaviour {
    private PixelSheet.Move move;
    private SpriteRenderer picture;
    private float clock;
    private int frame;

    // Dots cannot be turned to any angle, only by quarters: a turned dot is no dot.
    public static void Show(Vector2 at, bool right, bool vertical, bool twice = false) {
        var spark = new GameObject("Spark").AddComponent<PixelSpark>();
        spark.transform.position = at;
        if (vertical) spark.transform.rotation = Quaternion.Euler(0f, 0f, 90f);
        spark.move = PixelSheet.Load(twice ? "HitDouble" : "Hit")["hit"];
        spark.picture = spark.gameObject.AddComponent<SpriteRenderer>();
        spark.picture.sharedMaterial = PixelWorld.Plain;
        spark.picture.sprite = spark.move.frames[0];
        spark.picture.flipX = !right;
        spark.picture.flipY = Random.value < 0.5f;
        spark.picture.sortingOrder = 40;
    }

    // The game stands still for a moment when a blow lands. The light does not.
    private void Update() {
        clock += Mathf.Min(Time.unscaledDeltaTime, 0.05f);
        while (clock >= move.times[frame]) {
            clock -= move.times[frame];
            if (++frame == move.frames.Length) { Destroy(gameObject); return; }
        }
        picture.sprite = move.frames[frame];
    }
}
