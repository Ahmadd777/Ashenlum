using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.Rendering.Universal;

// A weapon still in the hands of whoever died with it. Pulling it free takes nearly all of the
// player's light, and then the place wakes: he has to win with the weapon, near death, where this
// game is strongest. Win and it is his. Walk away and it goes back.
public class WeaponShrine : Interactable {
    [SerializeField] private Weapon weapon;

    [Header("What stands there")]
    [SerializeField] private SpriteRenderer blade;
    [SerializeField] private SpriteRenderer halo;
    [SerializeField] private Light2D glow;

    [Header("The price")]
    [SerializeField, Range(0.05f, 1f)] private float leavesHealth = 0.3f;

    [Header("Who objects, in two waves. A spot for each")]
    [SerializeField] private GameObject[] first;
    [SerializeField] private Transform[] firstSpots;
    [SerializeField] private GameObject[] second;
    [SerializeField] private Transform[] secondSpots;
    // Further than this and he has given up.
    [SerializeField] private float leash = 30f;

    private readonly List<GameObject> foes = new();
    private Weapon before;
    private Coroutine trial;
    private float haloAlpha, light0;

    public bool Fighting => trial != null;
    public int Standing => foes.Count;

    private GameRunProfile Run => GameManager.Instance != null ? GameManager.Instance.activeRun : null;
    private bool Mine => Run != null && Run.OwnsWeapon(weapon);

    protected override string PromptVerb => "Pull free";
    protected override bool CanInteract => trial == null && !Mine;

    protected override void Awake() {
        base.Awake();
        if (weapon == null) Debug.LogError($"[WeaponShrine] '{name}' holds nothing.", this);
        if (halo != null) haloAlpha = halo.color.a;
        if (glow != null) light0 = glow.intensity;
    }

    private void Start() => Show(!Mine);

    // Death, a door, quitting: a weapon he has not earned never leaves with him.
    private void OnDestroy() {
        if (trial != null) Return();
    }

    private void LateUpdate() {
        if (halo == null || !halo.enabled) return;
        float breath = 0.8f + 0.2f * Mathf.Sin(Time.time * 1.6f);
        Color c = halo.color;
        c.a = haloAlpha * breath;
        halo.color = c;
        if (glow != null) glow.intensity = light0 * breath;
    }

    protected override void Interact() {
        if (Run == null || Player == null) return;
        trial = StartCoroutine(Trial(Player));
    }

    private IEnumerator Trial(Transform player) {
        before = Run.equippedWeapon;
        var health = player.GetComponentInParent<PlayerHealth>();

        SoundManager.Play(SoundId.WeaponPull);
        Show(false);
        Run.equippedWeapon = weapon;
        if (health != null) health.Drain(health.CurrentHP - Mathf.CeilToInt(health.MaxHP * leavesHealth));
        if (TimeManager.Instance != null) TimeManager.Instance.HitStop(0.15f);
        if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(0.7f, 2.4f, 2f);
        for (int i = 1; i < 4; i++) LightFlash.Ring(player.position, i * 1.8f, 0.3f, Color.white);
        Toast.Show("It takes your light. Win, and it is yours.", 3.5f);
        yield return new WaitForSeconds(1.1f);

        yield return Wave(player, first, firstSpots);
        yield return new WaitForSeconds(0.6f);
        yield return Wave(player, second, secondSpots);

        yield return new WaitForSeconds(0.5f);
        trial = null;
        Run.AddWeapon(weapon);
        SoundManager.Play(SoundId.Ability);
        // It gives back what it took: the lesson was the fight, not the walk home.
        if (health != null) health.Heal(health.MaxHP);
        LightFlash.Ring(player.position, 5f, 0.5f, Color.white);
        GameManager.Instance.SaveNow();
    }

    private IEnumerator Wave(Transform player, GameObject[] kinds, Transform[] spots) {
        for (int i = 0; i < kinds.Length; i++) {
            Vector3 at = spots[Mathf.Min(i, spots.Length - 1)].position;
            LightFlash.Streak(at + Vector3.up * 12f, at, 1.1f, Color.white);
            LightFlash.Ring(at + Vector3.up, 1.8f, 0.3f, Color.white);
            SoundManager.PlayFrom(SoundId.EnemyLunge, at);
            foes.Add(Instantiate(kinds[i], at, Quaternion.identity));
            yield return new WaitForSeconds(0.35f);
        }
        while (true) {
            // A dead one switches itself off or is destroyed, depending on its kind.
            foes.RemoveAll(f => f == null || !f.activeInHierarchy || (f.GetComponentInChildren<EnemyState>() is EnemyState s && s.IsDead));
            if (foes.Count == 0) yield break;
            if (player == null || Vector2.Distance(player.position, transform.position) > leash) { GiveUp(); yield break; }
            yield return null;
        }
    }

    private void GiveUp() {
        StopCoroutine(trial);
        Return();
        trial = null;
        foreach (GameObject f in foes) if (f != null) Destroy(f);
        foes.Clear();
        Show(true);
        Toast.Show("It went back to its hands", 2.5f);
    }

    private void Return() {
        if (Run != null && Run.equippedWeapon == weapon && !Mine) Run.equippedWeapon = before;
    }

    private void Show(bool there) {
        if (blade != null) blade.enabled = there;
        if (halo != null) halo.enabled = there;
        if (glow != null) glow.enabled = there;
    }
}
