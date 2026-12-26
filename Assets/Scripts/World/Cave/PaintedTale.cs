using UnityEngine;

// A story painted on the wall that happens while he walks past it. He goes back, and it goes back.
public class PaintedTale : MonoBehaviour {
    [SerializeField] private SpriteRenderer picture;
    [SerializeField] private Sprite[] frames;
    [SerializeField] private float from, to;

    private Transform hero;

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) hero = p.transform;
    }

    private void Update() {
        if (hero == null) return;
        picture.sprite = frames[Mathf.Clamp(Mathf.FloorToInt(Mathf.InverseLerp(from, to, hero.position.x) * frames.Length), 0, frames.Length - 1)];
    }
}
