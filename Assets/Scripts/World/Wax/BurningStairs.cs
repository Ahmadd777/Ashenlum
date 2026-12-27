using UnityEngine;

// A stair of candles that catches fire as he comes: every step gets lower while he climbs. Burned down, it grows again and waits for him.
public class BurningStairs : MonoBehaviour {
    [SerializeField] private Candle[] steps;
    [SerializeField] private float rests = 1.5f;

    private float down;
    private bool burning;

    private void OnTriggerEnter2D(Collider2D c) {
        if (burning || down > 0f || !c.CompareTag("Player")) return;
        burning = true;
        foreach (Candle s in steps) if (!s.Lit) s.Struck();
    }

    private void Update() {
        if (down > 0f) { down -= Time.deltaTime; return; }
        if (!burning) return;
        foreach (Candle s in steps) if (s.Lit) return;
        // All out. If he was carried far away they already stand again, and this does no harm.
        burning = false;
        down = rests + 3f;
        foreach (Candle s in steps) s.Regrow();
    }
}
