using UnityEngine;

// What his blow meets: anywhere on the trunk is good enough.
public class Wick : MonoBehaviour, IDamageable {
    [SerializeField] private Candle candle;
    [SerializeField] private float again = 0.35f;

    private float ready;

    public Candle Of => candle;

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        if (Time.time < ready) return false;
        ready = Time.time + again;
        candle.Struck();
        return false;
    }
}
