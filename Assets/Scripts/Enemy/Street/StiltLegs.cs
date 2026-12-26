using UnityEngine;

// What the hero can reach of the priest when the street is dry.
public class StiltLegs : MonoBehaviour, IDamageable {
    [SerializeField] private StiltPriestAI priest;
    private float struck = -9f;

    public bool TakeDamage(int damage, Vector2 attackerPos) {
        if (Time.time < struck + 0.2f) return false;
        struck = Time.time;
        priest.Chop();
        return false;
    }
}
