using UnityEngine;

// A picture that burns: one after the other, for ever.
public class Flames : MonoBehaviour {
    [SerializeField] private SpriteRenderer picture;
    [SerializeField] private Sprite[] frames;
    [SerializeField] private float perSecond = 7f;

    private float ahead;

    private void Awake() => ahead = Random.value * 10f;

    private void Update() => picture.sprite = frames[Mathf.FloorToInt((Time.time + ahead) * perSecond) % frames.Length];
}
