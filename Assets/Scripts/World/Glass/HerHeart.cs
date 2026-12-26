using UnityEngine;

// Her heart, under the wing. Two knocks and a long rest, slower than his own.
public class HerHeart : MonoBehaviour {
    [SerializeField] private SpriteRenderer look;
    [SerializeField] private Sprite[] beats;
    [SerializeField] private float every = 1.7f, second = 0.32f, fades = 0.26f;

    private void Update() {
        float t = Mathf.Repeat(Time.time, every);
        float strong = Mathf.Max(Knock(t), 0.7f * Knock(t - second));
        look.sprite = beats[Mathf.RoundToInt(strong * (beats.Length - 1))];
    }

    private float Knock(float t) => t < 0f || t > fades ? 0f : t < 0.06f ? t / 0.06f : 1f - (t - 0.06f) / (fades - 0.06f);
}
