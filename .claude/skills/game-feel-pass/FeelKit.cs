using System.Collections;
using UnityEngine;

/// <summary>
/// Drop-in game feel: frame-scaled hit-stop, decaying camera shake, eased slow motion.
/// Add to any object, assign the camera rig (the parent of your camera, so shake does not fight your aim),
/// then call FeelKit.I.Impact(speed) on hits and FeelKit.I.SlowMo() on the big moment.
/// Defaults are the values we shipped after playtesting. Tested on Unity 6000.7.0f1.
/// </summary>
public class FeelKit : MonoBehaviour
{
    public static FeelKit I { get; private set; }

    [Header("Camera shake")]
    public Transform cameraRig;
    public float shakeMaxAmplitude = 0.22f;
    public float shakeSeconds = 0.22f;
    [Tooltip("Amplitude per unit of impact speed.")]
    public float shakePerImpact = 0.012f;

    [Header("Hit-stop (about one frame; longer reads as input lag in reactive games)")]
    public float hitStopMinSeconds = 0.008f;
    public float hitStopMaxSeconds = 0.024f;
    [Tooltip("Impacts slower than this get shake only.")]
    public float hitStopMinImpact = 8f;

    [Header("Slow motion (for moments the player is not acting)")]
    public float slowMoScale = 0.2f;
    public float slowMoSeconds = 0.6f;
    [Range(0.05f, 0.5f)] public float slowMoRampFraction = 0.15f;

    Vector3 _home;
    float _amp, _until, _frame = 1f / 60f, _fixedBase;
    bool _stopping, _slow;

    void Awake()
    {
        I = this;
        _fixedBase = Time.fixedDeltaTime;
        if (cameraRig != null) _home = cameraRig.localPosition;
    }

    void Update()
    {
        _frame = Mathf.Lerp(_frame, Time.unscaledDeltaTime, 0.1f);
        if (cameraRig == null) return;
        if (Time.unscaledTime < _until)
        {
            float left = (_until - Time.unscaledTime) / shakeSeconds;
            cameraRig.localPosition = _home + (Vector3)(Random.insideUnitCircle * _amp * left * left);
        }
        else cameraRig.localPosition = _home;
    }

    /// <summary>Call on a hit. Bigger speed, bigger shake; fast hits also get a one-frame hit-stop.</summary>
    public void Impact(float speed, float weight = 1f)
    {
        float amp = Mathf.Min(shakeMaxAmplitude, speed * shakePerImpact);
        if (amp > _amp || Time.unscaledTime > _until) _amp = amp;
        _until = Time.unscaledTime + shakeSeconds;

        if (speed >= hitStopMinImpact && !_stopping && !_slow)
        {
            float frame = Mathf.Clamp(_frame, 1f / 120f, 1f / 30f);
            StartCoroutine(HitStop(Mathf.Clamp(frame * 0.9f * weight, hitStopMinSeconds, hitStopMaxSeconds)));
        }
    }

    IEnumerator HitStop(float seconds)
    {
        _stopping = true;
        float before = Time.timeScale;
        Time.timeScale = 0f;
        yield return new WaitForSecondsRealtime(seconds);
        if (!_slow) Time.timeScale = before;
        _stopping = false;
    }

    /// <summary>Hold slow motion, then ease back to full speed with smoothstep.</summary>
    public void SlowMo(float scale = -1f, float seconds = -1f)
    {
        if (!_slow) StartCoroutine(SlowRoutine(scale > 0 ? scale : slowMoScale, seconds > 0 ? seconds : slowMoSeconds));
    }

    IEnumerator SlowRoutine(float target, float dur)
    {
        _slow = true;
        float t = 0f, hold = 1f - slowMoRampFraction;
        while (t < dur)
        {
            float u = t / dur, s = target;
            if (u > hold)
            {
                float r = (u - hold) / slowMoRampFraction;
                s = Mathf.Lerp(target, 1f, r * r * (3f - 2f * r));
            }
            Time.timeScale = s;
            Time.fixedDeltaTime = _fixedBase * s;   // keeps physics smooth while slowed
            t += Time.unscaledDeltaTime;
            yield return null;
        }
        Restore();
    }

    public void Restore()
    {
        StopAllCoroutines();
        _stopping = _slow = false;
        Time.timeScale = 1f;
        Time.fixedDeltaTime = _fixedBase;
    }

    void OnDisable() { if (I == this) Restore(); }
}
