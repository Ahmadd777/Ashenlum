using UnityEngine;

// Try-out. The fire on his head is the only light in the painted cave, and it eats what he does: running and striking feed it, standing still lets it
// sink. The rule of the whole game holds here too: the less life he has left, the further it reaches, even when he stands.
public class CaveFire : MonoBehaviour {
    [Header("How it is fed")]
    [SerializeField] private float fullSpeed = 11f;
    [SerializeField] private float grows = 0.85f, sinks = 0.55f, grace = 0.35f;
    [SerializeField] private float perBlow = 0.22f;

    [Header("How far it reaches, in units")]
    [SerializeField] private float small = 3.1f;
    [SerializeField] private float great = 12.5f;
    [Tooltip("Added when he is hurt, and when he is nearly dead")]
    [SerializeField] private float hurt = 1.5f, dying = 5f;

    private static readonly int Fire = Shader.PropertyToID("_CaveFire"), Sun = Shader.PropertyToID("_CaveSun");

    private Transform hero;
    private CaveFlame flame;
    private Rigidbody2D rb;
    private PlayerHealth health;
    private PlayerCombat combat;
    private float idle, bare;
    private Vector2 at;

    // 0 a candle, 1 a torch.
    public static float Blaze { get; private set; }
    // 1 when he is nearly out: then it shows what nobody else sees.
    public static float Last { get; private set; }
    public static Vector3 SunLight;

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p == null) return;
        hero = p.transform;
        rb = p.GetComponent<Rigidbody2D>();
        health = p.GetComponent<PlayerHealth>();
        combat = p.GetComponentInChildren<PlayerCombat>();
        if (combat != null) combat.Swung += Struck;
        at = hero.position;
        flame = gameObject.AddComponent<CaveFlame>();
        flame.Carry(hero);
        SunLight = Vector3.zero;
        Blaze = Last = bare = 0f;
    }

    private void OnDestroy() {
        if (combat != null) combat.Swung -= Struck;
        SunLight = Vector3.zero;
    }

    private void Struck(Vector2 _) => Blaze = Mathf.Min(1f, Blaze + perBlow);

    private void LateUpdate() {
        if (hero == null) return;
        float pace = Mathf.Clamp01(rb.linearVelocity.magnitude / fullSpeed);
        idle = pace > 0.3f ? 0f : idle + Time.deltaTime;
        if (pace > Blaze) Blaze = Mathf.MoveTowards(Blaze, pace, grows * Time.deltaTime);
        else if (idle > grace) Blaze = Mathf.MoveTowards(Blaze, 0f, sinks * Time.deltaTime);

        var state = health.CurrentStabilityState;
        Last = Mathf.MoveTowards(Last, state == PlayerHealth.StabilityState.Low ? 1f : 0f, 1.6f * Time.deltaTime);
        bare = Mathf.MoveTowards(bare, state == PlayerHealth.StabilityState.Low ? dying : state == PlayerHealth.StabilityState.Mid ? hurt : 0f, 7f * Time.deltaTime);

        // The light sits in the flame, a little above his head.
        at = Vector2.Lerp(at, flame.Head + new Vector2(0f, 0.3f), 1f - Mathf.Exp(-22f * Time.deltaTime));
        Shader.SetGlobalVector(Fire, new Vector4(at.x, at.y, Mathf.Lerp(small, great, Blaze) + bare, Last));
        Shader.SetGlobalVector(Sun, SunLight);
    }
}
