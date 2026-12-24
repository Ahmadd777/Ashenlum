using UnityEngine;

// The hero is black, so the light has to be behind him. A soft pool in the colour of the region
// follows him a little late: wherever he stands is the brightest part of the picture.
public class HeroGlow : MonoBehaviour {
    [SerializeField] private float lag = 0.18f;
    [SerializeField] private Vector2 offset = new Vector2(0f, 1.2f);

    private Transform hero;
    private Vector3 speed;

    private void LateUpdate() {
        if (hero == null) {
            PlayerHealth health = FindFirstObjectByType<PlayerHealth>();
            if (health == null) return;
            hero = health.transform;
            transform.position = Goal();
        }
        transform.position = Vector3.SmoothDamp(transform.position, Goal(), ref speed, lag);
    }

    private Vector3 Goal() => new Vector3(hero.position.x + offset.x, hero.position.y + offset.y, transform.position.z);
}
