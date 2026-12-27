using UnityEngine;

// Joint three of the last phoenix. It draws breath, and everything is pulled to the middle; then the fire comes up. Only behind the jaw bone that has closed is he safe.
// After two fires it coughs, and its joint comes up.
public class BirdThroat : MonoBehaviour {
    [SerializeField] private SpriteRenderer fire;
    [SerializeField] private SpriteRenderer[] jaws;
    [SerializeField] private Sprite open, closed;
    [SerializeField] private Marrow joint;
    [SerializeField] private GameObject above;
    [SerializeField] private float floor, middle, half = 2.2f;
    [SerializeField] private float breath = 1.7f, burns = 0.9f, rests = 0.5f, coughs = 2.8f, pull = 5f;
    [SerializeField] private int fires = 4, damage = 20;

    public enum Does { Nothing, Breathes, Burns, Rests, Coughs }
    public Does Now { get; private set; }
    public float Safe => jaws[at].transform.position.x;
    public bool Out => joint.Woken;
    public Vector2 Joint => joint.transform.position;

    private PlayerHealth life;
    private PlayerMovement legs;
    private Rigidbody2D body;
    private float until;
    private int at, count, same;
    private bool struck;

    private void Start() {
        joint.gameObject.SetActive(false);
        above.SetActive(false);
        fire.enabled = false;
    }

    public void Sleep() { joint.gameObject.SetActive(false); fire.enabled = false; enabled = false; }

    private void OnDisable() { if (legs != null) legs.Gust = 0f; }

    private void Update() {
        if (life == null) {
            life = FindFirstObjectByType<PlayerHealth>();
            if (life == null) return;
            legs = life.GetComponent<PlayerMovement>();
            body = life.GetComponent<Rigidbody2D>();
        }
        if (Out) {
            if (above.activeSelf) return;
            above.SetActive(true);
            fire.enabled = false;
            legs.Gust = 0f;
            Now = Does.Nothing;
            Debug.Log("[THROAT] out");
            return;
        }
        bool here = body.position.y > floor && body.position.y < floor + 14f;
        if (Now == Does.Breathes) legs.Gust = here ? Mathf.Sign(middle - body.position.x) * pull * Mathf.Clamp01(Mathf.Abs(middle - body.position.x)) : 0f;
        if (Now == Does.Burns) Burn();
        if (Now == Does.Nothing) {
            if (!here) { until = Time.time + 1.2f; return; }
            if (Time.time > until) Begin();
            return;
        }
        if (Time.time < until) return;
        switch (Now) {
            case Does.Breathes:
                legs.Gust = 0f;
                Next(Does.Burns, burns);
                struck = false;
                fire.enabled = true;
                SoundManager.Play(SoundId.MatriarchGust);
                if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(burns, 2f, 2f);
                break;
            case Does.Burns:
                fire.enabled = false;
                if (++count % fires == 0) {
                    joint.gameObject.SetActive(true);
                    Next(Does.Coughs, coughs);
                } else Next(Does.Rests, rests);
                break;
            case Does.Coughs:
                joint.gameObject.SetActive(false);
                Next(Does.Rests, rests);
                break;
            default: Next(Does.Nothing, 0f); break;
        }
    }

    private void Begin() {
        // Never three times the same one.
        int next = same >= 2 ? 1 - at : Random.Range(0, jaws.Length);
        same = next == at ? same + 1 : 1;
        at = next;
        for (int i = 0; i < jaws.Length; i++) jaws[i].sprite = i == at ? closed : open;
        Next(Does.Breathes, breath);
    }

    private void Next(Does does, float seconds) { Now = does; until = Time.time + seconds; }

    private void Burn() {
        if (struck || body.position.y < floor || body.position.y > floor + 14f) return;
        if (Mathf.Abs(body.position.x - Safe) < half && body.position.y < floor + 3f) return;
        struck = true;
        life.TakeDamage(damage, body.position + Vector2.down);
        Debug.Log($"[THROAT] burned him at {body.position.x:0.0}, safe was {Safe:0.0}");
    }
}
