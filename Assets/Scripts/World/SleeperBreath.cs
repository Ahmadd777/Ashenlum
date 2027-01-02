using UnityEngine;

// Her breath, on the clock of her clip. One recording of six breaths of 4.4 seconds, each beginning with the breath out (Docs/Studio/Sound/HANDOFF.md).
public class SleeperBreath : MonoBehaviour {
    [SerializeField] private AudioClip breath;

    private const float Cycle = 4.4f;
    private static readonly float[] At = { 0f, 6f, 14f, 17f, 20f }, Level = { -4f, -8f, -14f, -26f, -64f };
    private AudioSource source;
    private AudioHighPassFilter light;
    private Transform hero;
    private float near, soft, open = 1f, closing;
    private bool listening;

    public bool Breathing => source != null && source.isPlaying && closing <= 0f;

    private void Awake() {
        source = gameObject.AddComponent<AudioSource>();
        source.clip = breath;
        source.loop = true;
        source.playOnAwake = false;
        source.volume = 0f;
        light = gameObject.AddComponent<AudioHighPassFilter>();
        light.cutoffFrequency = 320f;
        light.enabled = false;
    }

    // from: seconds into the clip that begins now.
    public void Breathe(Transform who, float from, bool listen) {
        if (breath == null) return;
        if (SoundManager.Instance != null) source.outputAudioMixerGroup = SoundManager.Instance.SfxGroup;
        hero = who;
        light.enabled = listening = listen;
        closing = 0f;
        open = 1f;
        Set();
        source.time = Mathf.Min(Cycle * Random.Range(0, 6) + from, breath.length - 0.01f);
        source.Play();
    }

    public void Hush(float seconds) => closing = 1f / seconds;

    private void Update() {
        if (!source.isPlaying) return;
        if (closing > 0f && (open -= closing * Time.deltaTime) <= 0f) { source.Stop(); return; }
        Set();
    }

    private static float Decibel(float d) {
        for (int i = 1; i < At.Length; i++) if (d < At[i]) return Mathf.Lerp(Level[i - 1], Level[i], Mathf.InverseLerp(At[i - 1], At[i], d));
        return -80f;
    }

    private void Set() {
        if (hero == null) return;
        float dx = transform.position.x - hero.position.x, d = Vector2.Distance(transform.position, hero.position);
        // He stays beside her: it sinks, so that it does not tire him.
        near = d < 6f ? near + Time.deltaTime : 0f;
        soft = Mathf.MoveTowards(soft, near > 8f ? -4f : 0f, (near > 8f ? 1f : 4f) * Time.deltaTime);
        source.volume = Mathf.Max(0f, open) * Mathf.Pow(10f, (Decibel(d) + soft + (listening ? 4f : 0f)) / 20f);
        source.panStereo = Mathf.Clamp(dx / 10f, -0.7f, 0.7f);
    }
}
