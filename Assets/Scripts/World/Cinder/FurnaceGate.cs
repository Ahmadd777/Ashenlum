using System.Collections;
using UnityEngine;

// An iron plate that slides away once its igniters burn.
public class FurnaceGate : MonoBehaviour {
    [SerializeField] private string igniters;
    [SerializeField] private Vector2 slide = new Vector2(5f, 0f);
    [SerializeField] private float time = 1.2f;

    private bool open;

    private void OnEnable() => Igniter.Lit += Check;
    private void OnDisable() => Igniter.Lit -= Check;

    // Already open when he comes back: nobody should watch it twice.
    private void Start() {
        if (Igniter.AllLit(igniters)) gameObject.SetActive(false);
    }

    private void Check() {
        if (open || !Igniter.AllLit(igniters)) return;
        open = true;
        StartCoroutine(Slide());
    }

    private IEnumerator Slide() {
        Vector3 from = transform.position;
        for (float t = 0f; t < time; t += Time.deltaTime) {
            transform.position = from + (Vector3)slide * Mathf.SmoothStep(0f, 1f, t / time);
            yield return null;
        }
        gameObject.SetActive(false);
    }
}
