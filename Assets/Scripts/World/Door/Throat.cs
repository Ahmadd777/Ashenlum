using System.Collections;
using UnityEngine;
using UnityEngine.SceneManagement;

// The way between two places. It is drawn in both scenes, dot for dot the same, and its middle is nothing but dark. The next scene loads while
// he is in there and takes him over at the same spot, with the same speed and the same camera. The picture stands still for a moment then, but
// the camera goes with him: in the dark, standing still and falling look the same.
[DefaultExecutionOrder(60)]
public class Throat : MonoBehaviour {
    [SerializeField] private string id;
    [Tooltip("Empty: he only ever comes out here")] [SerializeField] private string sceneToLoad;
    [SerializeField] private string targetId;
    [Tooltip("The way out of this scene")] [SerializeField] private Vector2 way = Vector2.down;
    [SerializeField] private float half = 5f;

    [Header("Seen from the middle, in units")]
    [Tooltip("From here on the whole screen is dark, so the loading may cost a frame")] [SerializeField] private float dark = 12.5f;
    [Tooltip("The camera stays on the middle line this far, and is free after the second")] [SerializeField] private float held = 26f;
    [SerializeField] private float free = 40f;

    // How far he is put back when the next scene is not ready. In the dark that is not to be seen either.
    private const float Again = 1.5f, Patience = 14f;
    private const float Armed = 3f, ShortFrame = 1f / 30f;
    private const int CalmFrames = 12;

    private struct Load { public (int, float) pace; public string id; public Vector2 offset, velocity, held, eye; public Vector3 tracked; public bool right; }

    private static Load? carried;
    private static AsyncOperation next;
    private static string nextScene;
    private static Throat here;
    // Where the camera stood to him when he was handed over. It stays there until the new one has found its own pace.
    private static Vector2 stood, seen;
    private static float since = float.NegativeInfinity;
    private const float Stays = 0.9f, LetsGo = 2f;

    private Rigidbody2D hero;
    private PlayerMovement movement;
    private CameraManager eye;
    private bool armed, gone;

    public string SceneToLoad => sceneToLoad;

    // Play mode can start without reloading scripts.
    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void Clear() { carried = null; next = null; nextScene = null; here = null; since = float.NegativeInfinity; }

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p == null) return;
        hero = p.GetComponent<Rigidbody2D>();
        movement = p.GetComponent<PlayerMovement>();
        eye = FindFirstObjectByType<CameraManager>();
        if (carried is not Load c || c.id != id) return;
        carried = null;
        Vector2 at = (Vector2)transform.position + c.offset;
        hero.transform.position = at;
        movement.Arrive(at, c.velocity, c.held, c.right, c.pace);
        if (eye != null) eye.Carry(at + c.eye, c.tracked);
        here = this;
        stood = c.eye;
        since = Time.time;
        StartCoroutine(Calm());
    }

    private void OnDestroy() { if (here == this) here = null; }

    // The first frame after the change is a long one. Its time must not turn into way.
    private static IEnumerator Calm() {
        float before = Time.maximumDeltaTime;
        Time.maximumDeltaTime = ShortFrame;
        for (int i = 0; i < CalmFrames; i++) yield return null;
        Time.maximumDeltaTime = before;
    }

    // Before the middle it is less than nothing, beyond it more.
    // Between two places. Whoever wants to say where he has arrived waits until this is over.
    public static bool Within => here != null && here.hero != null && Mathf.Abs(here.Depth(here.hero.position)) < 24f;

    private float Depth(Vector2 at) => Vector2.Dot(at - (Vector2)transform.position, way);
    private float Beside(Vector2 at) => Mathf.Abs(Vector2.Dot(at - (Vector2)transform.position, new Vector2(-way.y, way.x)));

    private void Update() {
        if (hero == null || gone) return;
        Vector2 at = hero.position;
        float depth = Depth(at);
        if (Beside(at) > half || Mathf.Abs(depth) > free) { if (here == this) here = null; return; }
        here = this;
        if (depth < -Armed) armed = true;
        if (string.IsNullOrEmpty(sceneToLoad) || !armed || depth < -dark) return;

        // Coming out of here he does not want to go back: nothing is loaded behind him.
        if (next == null && depth < 0f && Vector2.Dot(hero.linearVelocity, way) < -1f) return;
        if (next == null) {
            next = SceneManager.LoadSceneAsync(sceneToLoad);
            next.allowSceneActivation = false;
            nextScene = sceneToLoad;
        }
        // Another place still waits from a passage he turned back in. It would have been let in here instead of this one.
        if (nextScene != sceneToLoad) {
            if (depth >= 0f) { gone = true; GameManager.Instance.GoToScene(sceneToLoad, targetId); }
            return;
        }
        if (depth < 0f) return;
        // A jump or a dash would break off in the middle. The picture is the same on both sides for a long way, so there is time to wait for his feet.
        if (Mathf.Abs(way.x) > 0.5f && depth < Patience && !movement.Walks) return;
        if (next.progress < 0.9f) {
            hero.position = at - way * Again;
            if (eye != null) eye.Shift(-way * Again);
            return;
        }
        gone = true;
        // From where he was drawn, not from where his body is: that is up to a step ahead, and he would jump by it. One frame further on, because
        // his body needs that long over there before it moves again.
        carried = new Load { id = targetId, offset = (Vector2)hero.transform.position + hero.linearVelocity * Mathf.Min(Time.deltaTime, ShortFrame) - (Vector2)transform.position, velocity = hero.linearVelocity, held = movement.MoveInput, right = movement.FacesRight, pace = movement.Pace,
                             eye = seen, tracked = eye != null ? eye.Tracked : Vector3.zero };
        AsyncOperation ready = next;
        next = null;
        GameManager.Instance.Cross(sceneToLoad, targetId, ready);
    }

    // He turned round, or died in there: the scene that waits has to be let in before any other can be loaded.
    public static IEnumerator LetGo() {
        if (next == null) yield break;
        AsyncOperation waiting = next;
        next = null;
        GameManager.Instance.Passing = nextScene;
        waiting.allowSceneActivation = true;
        while (!waiting.isDone) yield return null;
        GameManager.Instance.Passing = null;
    }

    // In here the camera keeps to the middle line and no room holds it. It only depends on where he is, so it is the same on both sides.
    public static void Frame(Vector2 at, Vector2 wish, ref float x, ref float y) {
        if (here == null) return;
        wish = Vector2.Lerp(at + stood, wish, Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(Stays, LetsGo, Time.time - since)));
        float w = 1f - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(here.held, here.free, Mathf.Abs(here.Depth(at))));
        Vector2 middle = here.transform.position;
        bool falls = Mathf.Abs(here.way.y) > 0.5f;
        x = Mathf.Lerp(x, falls ? middle.x : wish.x, w);
        y = Mathf.Lerp(y, falls ? wish.y : middle.y, w);
        // From the same frame as his place, or the picture jumps by one step of his.
        seen = new Vector2(x, y) - at;
    }
}
