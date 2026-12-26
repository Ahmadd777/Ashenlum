using UnityEngine;

public class LumenDropper : MonoBehaviour {
    [Header("Drop Settings")]
    [SerializeField] private GameObject lumenPrefab;
    [SerializeField] private int minDrop = 4;
    [SerializeField] private int maxDrop = 6;

    // Greedy Flame pays for danger, and charges for safety.
    private static float Greed() {
        GameRunProfile run = GameManager.Instance != null ? GameManager.Instance.activeRun : null;
        float worn = run != null ? run.Worn(TalismanType.GreedyFlame) : 0f;
        if (worn <= 0f) return 1f;

        PlayerHealth player = FindFirstObjectByType<PlayerHealth>();
        if (player == null) return 1f;
        return player.CurrentStabilityState switch {
            PlayerHealth.StabilityState.Low => worn,
            PlayerHealth.StabilityState.High => 0.5f,
            _ => 1f
        };
    }

    public void Drop() {
        Give(Mathf.Max(1, Mathf.RoundToInt(Random.Range(minDrop, maxDrop + 1) * Greed())));
    }

    // So many and no more: what somebody took from him comes back whole.
    public void Give(int amount) {
        for (int i = 0; i < amount; i++) {
            Vector2 spawnPos = (Vector2)transform.position + Random.insideUnitCircle * 0.3f;
            Instantiate(lumenPrefab, spawnPos, Quaternion.identity);
        }
    }
}