using System.Collections;
using UnityEngine;

// Something to throw the first fire at. It hurts nobody and stops nobody, and what burned once stays burnt.
public class DryBrush : MonoBehaviour {
    [SerializeField] private string burntId = "ember_brush";
    [SerializeField] private SpriteRenderer whole;
    [SerializeField] private SpriteRenderer[] tufts;
    [Tooltip("Row after row: cold, catches, burns, dies, burnt")] [SerializeField] private Sprite[] pictures;
    [SerializeField] private int perTuft = 14;
    [SerializeField] private float between = 0.15f, step = 0.09f, last = 0.22f;
    [SerializeField] private Vector2 size = new(4.2f, 2f);

    private bool burnt;

    private void OnEnable() => FireTongue.Passed += Passed;
    private void OnDisable() => FireTongue.Passed -= Passed;

    private void Start() {
        burnt = GameManager.Instance != null && GameManager.Instance.HasSeenEvent(burntId);
        whole.enabled = !burnt;
        for (int i = 0; i < tufts.Length; i++) {
            tufts[i].enabled = burnt;
            tufts[i].sprite = pictures[i * perTuft + perTuft - 1];
        }
    }

    private void Passed(Vector2 from, Vector2 to) {
        if (burnt) return;
        Vector2 low = transform.position, high = low + size;
        if (Mathf.Max(from.x, to.x) < low.x || Mathf.Min(from.x, to.x) > high.x || Mathf.Max(from.y, to.y) < low.y || Mathf.Min(from.y, to.y) > high.y) return;
        burnt = true;
        GameManager.Instance.RegisterEvent(burntId);
        whole.enabled = false;
        bool fromLeft = from.x < low.x + size.x * 0.5f;
        for (int i = 0; i < tufts.Length; i++) StartCoroutine(Burn(i, (fromLeft ? i : tufts.Length - 1 - i) * between));
    }

    private IEnumerator Burn(int tuft, float wait) {
        tufts[tuft].enabled = true;
        tufts[tuft].sprite = pictures[tuft * perTuft];
        yield return new WaitForSeconds(wait);
        SoundManager.PlayFrom(SoundId.Ignite, tufts[tuft].transform.position, 0.6f);
        for (int i = 1; i < perTuft; i++) {
            tufts[tuft].sprite = pictures[tuft * perTuft + i];
            yield return new WaitForSeconds(i < perTuft - 3 ? step : last);
        }
    }
}
