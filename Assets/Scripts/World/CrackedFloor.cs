using UnityEngine;

// A floor that only a Light Dive breaks. Broken once, it stays broken.
public class CrackedFloor : MonoBehaviour {
    [SerializeField] private string floorId;
    [SerializeField] private Color light = new Color(0.86f, 0.72f, 1f);

    private void Start() {
        if (GameManager.Instance != null && GameManager.Instance.IsWallBroken(floorId)) gameObject.SetActive(false);
    }

    public void Break() {
        if (!gameObject.activeSelf) return;
        GameManager.Instance.RegisterBrokenWall(floorId);

        Bounds b = GetComponent<Collider2D>().bounds;
        for (int i = 0; i < 6; i++) {
            var from = new Vector2(Mathf.Lerp(b.min.x, b.max.x, (i + 0.5f) / 6f), b.max.y);
            LightFlash.Streak(from, from + new Vector2(Random.Range(-1.2f, 1.2f), Random.Range(1.2f, 3f)), 0.3f, light);
        }
        SoundManager.Play(SoundId.Break);
        gameObject.SetActive(false);
    }
}
