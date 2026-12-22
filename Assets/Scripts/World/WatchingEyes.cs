using UnityEngine;

// Eyes in the dark. They watch from far off and shut when the player comes close, so nobody ever
// finds out whose they were.
public class WatchingEyes : MonoBehaviour {
    [SerializeField] private float shyDistance = 7f;
    [SerializeField] private float openSpeed = 5f;

    private Transform player;
    private Vector3 size;
    private float open, nextBlink;

    private void Start() {
        size = transform.localScale;
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) player = p.transform;
        nextBlink = Time.time + Random.Range(1f, 5f);
    }

    private void Update() {
        bool watching = player == null || Vector2.Distance(player.position, transform.position) > shyDistance;
        if (Time.time > nextBlink) {
            watching = false;
            if (Time.time > nextBlink + 0.18f) nextBlink = Time.time + Random.Range(3f, 6f);
        }
        open = Mathf.MoveTowards(open, watching ? 1f : 0f, openSpeed * Time.deltaTime);
        transform.localScale = new Vector3(size.x, size.y * open, size.z);
    }
}
