using UnityEngine;

// What the fire shows is there. A painted branch carries him while the light is on it. The secret one is only lit by somebody who is nearly out.
public class PaintedBranch : MonoBehaviour {
    [SerializeField] private Collider2D ground;
    [SerializeField] private SpriteRenderer picture;
    [SerializeField] private bool secret;
    [Tooltip("How much fire it needs, and how long it still holds after that")]
    [SerializeField] private float needs = 0.22f, holds = 0.4f;

    private float left;

    private void Update() {
        bool lit = secret ? CaveFire.Last > 0.5f : CaveFire.Blaze > needs || CaveFire.Last > 0.5f;
        left = lit ? holds : left - Time.deltaTime;
        ground.enabled = left > 0f;
        // It trembles before it lets go.
        picture.transform.localPosition = new Vector3(lit || left <= 0f ? 0f : Mathf.Round(Mathf.Sin(Time.time * 70f)) / 16f, 0f, 0f);
    }
}
