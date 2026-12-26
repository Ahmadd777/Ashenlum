using UnityEngine;

// Once the nest is off its chains, the rest of the sky goes down past it: towers, clouds, ends of chains. The near ones faster than the far ones.
public class Rising : MonoBehaviour {
    [SerializeField] private SpriteRenderer[] things;
    [SerializeField] private float[] speeds;
    [SerializeField] private float left, right, low, high;

    private float[] y;
    private float now;
    private bool on;

    private void Awake() {
        y = new float[things.Length];
        for (int i = 0; i < things.Length; i++) {
            // All wait above the picture, spread so that they do not come as one.
            y[i] = high + 26f * i / things.Length * speeds[i] / 6f;
            Put(i);
            things[i].enabled = false;
        }
    }

    public void Set(bool goes) => on = goes;

    private void Put(int i) {
        float dot = 1f / PixelWorld.DotsPerUnit;
        things[i].transform.position = new Vector3(things[i].transform.position.x, Mathf.Round(y[i] / dot) * dot, 0f);
    }

    private void Update() {
        // At the end it slows down, but nothing is left hanging in the picture.
        now = Mathf.MoveTowards(now, on ? 1f : 0.35f, Time.deltaTime * 0.4f);
        for (int i = 0; i < things.Length; i++) {
            bool waits = y[i] >= high;
            if (!on && (waits || y[i] < low)) { things[i].enabled = false; continue; }
            y[i] -= speeds[i] * now * Time.deltaTime;
            things[i].enabled = true;
            if (y[i] < low && on) {
                y[i] = high + Random.Range(1f, 9f);
                things[i].transform.position = new Vector3(Random.Range(left, right), 0f, 0f);
            }
            Put(i);
        }
    }
}
