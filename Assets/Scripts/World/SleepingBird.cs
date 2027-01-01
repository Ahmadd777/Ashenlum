using System.Collections;
using UnityEngine;

// What the bird that is given life does with it: it wakes once and stays awake.
public class SleepingBird : MonoBehaviour {
    [SerializeField] private TimedClips clips;
    [SerializeField] private string lampId = "ember_bird";

    private SpriteRenderer shine;
    private Coroutine answer;

    private void OnEnable() {
        HungryLamp.Fed += OnFed;
        LampSleeper.ColdStruck += OnStruck;
    }

    private void OnDisable() {
        HungryLamp.Fed -= OnFed;
        LampSleeper.ColdStruck -= OnStruck;
    }

    // He strikes the cold roots: a spark runs from them to her along the floor, and she glows. That is where the fire has to come from.
    private void OnStruck(string id, Vector2 at) {
        if (id != lampId || clips.Playing != "sleep") return;
        if (answer != null) StopCoroutine(answer);
        answer = StartCoroutine(Answer(at));
    }

    private IEnumerator Answer(Vector2 at) {
        if (shine == null) {
            shine = new GameObject("Shine").AddComponent<SpriteRenderer>();
            shine.sprite = Resources.Load<Sprite>("Pixel/Glow");
            shine.sharedMaterial = Resources.Load<Material>("Pixel/Light");
            shine.sortingOrder = 6;
            shine.transform.SetParent(transform.parent, true);
        }
        Vector2 her = transform.position;
        float whole = shine.sprite.bounds.size.x;
        shine.enabled = true;
        for (float t = 0f; t < 0.4f; t += Time.deltaTime) {
            Light(new Vector2(Mathf.Lerp(at.x, her.x, t / 0.4f), her.y + 0.3f), 1.6f / whole, 1f);
            yield return null;
        }
        SoundManager.PlayFrom(SoundId.BirdFeathers, her);
        for (float t = 0f; t < 0.8f; t += Time.deltaTime) {
            Light(her + Vector2.up * 2f, 9f / whole, 0.8f * Mathf.Sin(t / 0.8f * Mathf.PI));
            yield return null;
        }
        shine.enabled = false;
    }

    private void Light(Vector2 at, float size, float k) {
        shine.transform.position = at;
        shine.transform.localScale = Vector3.one * size;
        shine.color = new Color(1f, 0.6f, 0.28f, 1f) * k;
    }
    private void Start() => clips.Play(HungryLamp.IsLit(lampId) ? "awake" : "sleep");

    private void OnFed(string id) {
        if (id == lampId) clips.Play("wake");
    }

    private void Update() {
        if (clips.Playing == "wake" && clips.Done) clips.Play("awake");
    }
}
