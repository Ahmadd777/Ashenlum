using UnityEngine;

// A blow near death leaves fire on whoever it met: a burst at the wound, then small flames on his feathers for as long as he would like to shake them off.
// It only shows. The blow has already taken all the life it takes.
public class Burning : MonoBehaviour {
    private const float Lasts = 0.6f;

    // True while a blow that burns is being dealt. Who dies of it leaves cinders and no body.
    public static bool Blow { get; set; }

    private class Flame { public SpriteRenderer picture; public Vector2 share; public float clock; public int frame; public bool ending; }

    private readonly Flame[] flames = new Flame[2];
    private SpriteRenderer body;
    private Collider2D flesh;
    private PixelSheet.Move loop, end;
    private float until;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void Forget() => Blow = false;

    // Drawn for a blow to the right. It runs with the game's clock, so the first picture stands through the pause of the hit.
    public static void Burst(Vector2 at, Vector2 dir, bool small) => PixelSpark.Fire(at, dir, small ? "BurstSmall" : "Burst");

    // How many flames: two for the blade, one for the thrown fire. Struck again, they only burn longer.
    public static void On(EnemyHealth foe, Collider2D touched, int count) {
        if (foe == null || !foe.isActiveAndEnabled) return;
        if (!foe.TryGetComponent(out Burning fire)) {
            fire = foe.gameObject.AddComponent<Burning>();
            fire.body = foe.GetComponent<SpriteRenderer>();
            var sheet = PixelSheet.Load("OnFoe");
            fire.loop = sheet["burn"];
            fire.end = sheet["end"];
        }
        fire.flesh = touched;
        fire.until = Time.time + Lasts;
        for (int i = 0; i < count; i++) fire.Light(i);
        fire.enabled = true;
    }

    private void Light(int i) {
        Flame f = flames[i] ??= new Flame { share = i == 0 ? new Vector2(0.22f, 0.1f) : new Vector2(-0.2f, 0.28f) };
        if (f.picture == null) {
            f.picture = new GameObject("Flame").AddComponent<SpriteRenderer>();
            f.picture.sharedMaterial = PixelWorld.Plain;
            f.picture.enabled = false;
        }
        // The second burns two pictures behind the first: together they would look like one stamp.
        if (!f.picture.enabled || f.ending) { f.frame = i * 2 % loop.frames.Length; f.clock = 0f; }
        f.ending = false;
        f.picture.enabled = true;
    }

    private void LateUpdate() {
        bool any = false;
        foreach (Flame f in flames) {
            if (f == null || f.picture == null || !f.picture.enabled) continue;
            f.clock += Time.deltaTime;
            if (!f.ending && Time.time >= until) { f.ending = true; f.frame = 0; f.clock = 0f; }
            PixelSheet.Move move = f.ending ? end : loop;
            while (f.clock >= move.times[f.frame]) {
                f.clock -= move.times[f.frame];
                if (++f.frame < move.frames.Length) continue;
                f.frame = 0;
                if (f.ending) { f.picture.enabled = false; break; }
            }
            if (!f.picture.enabled) continue;
            any = true;
            Bounds on = flesh != null && flesh.enabled ? flesh.bounds : body.bounds;
            float ahead = body.flipX ? -1f : 1f;
            Vector2 at = (Vector2)on.center + new Vector2(on.size.x * f.share.x * ahead, on.size.y * f.share.y);
            f.picture.transform.position = new Vector3(Mathf.Round(at.x * 16f) / 16f, Mathf.Round(at.y * 16f) / 16f, body.transform.position.z);
            f.picture.sprite = move.frames[f.frame];
            f.picture.sortingLayerID = body.sortingLayerID;
            f.picture.sortingOrder = body.sortingOrder + 1;
        }
        if (!any) enabled = false;
    }

    // He died, or the room is left.
    private void OnDisable() {
        foreach (Flame f in flames) if (f != null && f.picture != null) f.picture.enabled = false;
    }

    private void OnDestroy() {
        foreach (Flame f in flames) if (f != null && f.picture != null) Destroy(f.picture.gameObject);
    }
}
