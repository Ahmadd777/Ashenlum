using UnityEngine;

// Brambles that shut a place. They come out of the ground, or along the top, and are gone when they are switched off.
public class Hedge : MonoBehaviour {
    [SerializeField] private SpriteRenderer look;
    [SerializeField] private Vector2 full;
    [SerializeField] private bool sideways;
    [SerializeField] private float time = 0.7f;

    private float grown;

    private void OnEnable() {
        grown = 0f;
        Show();
        SoundManager.PlayFrom(SoundId.MotherReed, transform.position);
    }

    private void Update() {
        if (grown >= 1f) return;
        grown = Mathf.Min(1f, grown + Time.deltaTime / time);
        Show();
    }

    private void Show() {
        float k = 1f - (1f - grown) * (1f - grown), long_ = Mathf.Max(0.0625f, Mathf.Round((sideways ? full.x : full.y) * k * PixelWorld.DotsPerUnit) / PixelWorld.DotsPerUnit);
        look.size = sideways ? new Vector2(long_, full.y) : new Vector2(full.x, long_);
    }
}
