using System.Collections;
using UnityEngine;

// The names that were crossed out on the empty page. With the Librarian dead they stand there again.
public class GivenBack : MonoBehaviour {
    [SerializeField] private SpriteRenderer names;
    [SerializeField] private string after = "HollowLibrarian";
    [SerializeField] private float takes = 3f;

    private IEnumerator Start() {
        bool Dead() => GameManager.Instance != null && GameManager.Instance.activeRun.defeatedBosses.Contains(after);
        names.enabled = true;
        if (Dead()) yield break;
        names.enabled = false;
        while (!Dead()) yield return new WaitForSeconds(0.5f);
        yield return new WaitForSeconds(2f);
        names.enabled = true;
        for (float t = 0f; t < takes; t += Time.deltaTime) { names.color = new Color(1f, 1f, 1f, Mathf.Floor(t / takes * 8f) / 8f); yield return null; }
        names.color = Color.white;
    }
}
