using UnityEngine;

// A weathercock on a pole. It looks where the wind goes, and it turns before he feels it.
public class Vane : MonoBehaviour {
    [SerializeField] private WindStream wind;
    [SerializeField] private SpriteRenderer picture;
    [Tooltip("With the wind, from the front, against it")] [SerializeField] private Sprite[] looks;

    private void Update() {
        float f = wind.Flow;
        picture.sprite = looks[f > 0.55f ? 0 : f < -0.55f ? 2 : 1];
    }
}
