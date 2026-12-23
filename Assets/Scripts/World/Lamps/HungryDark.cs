using UnityEngine;

// The air of the Archive. Away from every lamp it drinks his light, a little at a time, and it always
// stops while there is some left: it wants him weak, and in this game weak is strong.
public class HungryDark : MonoBehaviour {
    [SerializeField] private Rect[] rooms;
    [SerializeField] private float patience = 2.5f;
    [SerializeField] private float every = 0.5f;
    [SerializeField] private int takes = 1;
    [SerializeField, Range(0f, 1f)] private float leaves = 0.25f;

    private PlayerHealth health;
    private float alone, next;
    private bool told;

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) health = p.GetComponentInParent<PlayerHealth>();
    }

    private void Update() {
        if (health == null || UIState.Busy) return;
        Vector2 at = health.transform.position;
        bool inside = false;
        foreach (Rect r in rooms) inside |= r.Contains(at);
        if (!inside || PlayerLantern.Owned || OilLamp.InLight(at)) { alone = 0f; next = 0f; return; }

        alone += Time.deltaTime;
        if (alone < patience || alone < patience + next || health.CurrentHP <= health.MaxHP * leaves) return;
        if (next == 0f) {
            SoundManager.Play(SoundId.DarkDrain);
            if (!told) { told = true; Toast.Show("The dark drinks. Strike a lamp.", 3f, new Color(0.7f, 0.8f, 1f)); }
        }
        next += every;
        health.Drain(takes);
    }
}
