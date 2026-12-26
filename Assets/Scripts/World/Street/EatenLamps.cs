using System.Collections;
using UnityEngine;

// The lamps of the square burn again when she no longer has them.
public class EatenLamps : MonoBehaviour {
    [SerializeField] private RegionEncounter encounter;
    [SerializeField] private LampEater she;
    [SerializeField] private GameObject[] lights;

    private void Awake() { if (she != null) she.Freed += Light; }
    private void OnDestroy() { if (she != null) she.Freed -= Light; }

    private void Start() {
        foreach (GameObject g in lights) g.SetActive(encounter.Beaten);
    }

    private void Light() => StartCoroutine(Burn());

    private IEnumerator Burn() {
        foreach (GameObject g in lights) {
            SoundManager.PlayFrom(SoundId.Ignite, g.transform.position);
            // It catches at the third try, as such lamps do.
            foreach (float wait in new[] { 0.06f, 0.12f, 0.1f, 0.08f, 0.2f }) {
                g.SetActive(!g.activeSelf);
                yield return new WaitForSeconds(wait);
            }
            g.SetActive(true);
        }
    }
}
