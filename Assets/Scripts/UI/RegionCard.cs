using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

// The moment of arrival: walking through a gate into another region writes its name across the
// screen. It never takes the controls away. Built from code and spawned by GamepadSupport.
public class RegionCard : MonoBehaviour {
    [SerializeField] private float wait = 0.45f;
    [SerializeField] private float enter = 0.9f;
    [SerializeField] private float stay = 1.9f;
    [SerializeField] private float leave = 0.9f;

    private const float TitleAt = -295f, LineAt = -372f, UnderAt = -410f;

    private static string expected;

    private CanvasGroup card;
    private TextMeshProUGUI title, under;
    private RectTransform line;
    private float began = -1f;
    private bool sounded;

    // Only a gate announces: a death or a trip to the shop is not an arrival.
    public static void Expect(string scene) => expected = scene;

    private static string LineOf(string scene) => scene switch {
        "Emberfall"   => "Where you fell",
        "Town"        => "Nobody here has touched the ground in years",
        "Glass"       => "Walk softly",
        "Start"       => "Where the last light fell",
        "Right"       => "The wood that still breathes",
        "Mire"        => "Every lamp here is hungry",
        "Street"      => "Ring, and it all comes back up",
        "Engine"      => "Listen, then walk",
        "CinderWorks" => "The fires went out. Not all of them.",
        "Sky"         => "It only wanted to leave",
        "Swift"       => "Nobody asked you to",
        "Book"        => "What is written here has happened",
        "DimArchive"  => "Read quietly. It is listening.",
        "MirrorLake"  => "Somebody down there is still you",
        "Bones"       => "It burned for everyone, until it could not",
        "Ascent"      => "Everything you crossed, once more",
        "Finish"      => "What is left of the sun",
        _             => "",
    };

    private void OnEnable() => SceneManager.sceneLoaded += Arrived;
    private void OnDisable() => SceneManager.sceneLoaded -= Arrived;

    private void Arrived(Scene scene, LoadSceneMode mode) {
        bool mine = scene.name == expected;
        expected = null;
        began = -1f;
        if (card != null) card.alpha = 0f;
        if (!mine || MapData.Loaded == null || MapData.Loaded.Find(scene.name) == null) return;

        if (card == null) Build();
        title.text = MapData.TitleOf(scene.name);
        under.text = LineOf(scene.name);
        // In the book he walks on letters as tall as himself: the name goes below them, not across.
        float down = scene.name == "Book" ? 112f : 0f;
        title.rectTransform.anchoredPosition = new Vector2(0f, TitleAt - down);
        line.anchoredPosition = new Vector2(0f, LineAt - down + (down > 0f ? 12f : 0f));
        under.rectTransform.anchoredPosition = new Vector2(0f, UnderAt - down + (down > 0f ? 18f : 0f));
        title.color = Color.Lerp(DoorSign.TintOf(scene.name), Color.white, 0.6f);
        line.GetComponent<Image>().color = DoorSign.TintOf(scene.name);
        began = Time.unscaledTime + wait;
        sounded = false;
    }

    private void Update() {
        if (began >= 0f && !sounded && Throat.Within) began = Mathf.Max(began, Time.unscaledTime + 0.15f);
        if (began < 0f || Time.unscaledTime < began) return;
        float t = Time.unscaledTime - began, end = enter + stay + leave;
        // A menu opened in the middle of it wins.
        if (t > end || UIState.PanelOpen) { card.alpha = 0f; began = -1f; return; }
        if (!sounded) { sounded = true; SoundManager.Play(SoundId.Arrive); }

        float grow = 1f - Mathf.Pow(1f - Mathf.Clamp01(t / enter), 3f);
        card.alpha = Mathf.Min(grow, Mathf.Clamp01((end - t) / leave));
        // The letters drift apart the whole time, so the words are never quite still.
        DotLetters.Apart(title, Mathf.RoundToInt(Mathf.Lerp(0f, 4f, grow) + t * 0.4f));
        line.sizeDelta = new Vector2(Mathf.Lerp(0f, 760f, grow), 3f);
    }

    private void Build() {
        var go = new GameObject("RegionCanvas", typeof(Canvas), typeof(CanvasScaler), typeof(CanvasGroup));
        go.transform.SetParent(transform, false);
        var canvas = go.GetComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        canvas.sortingOrder = 30;
        var scaler = go.GetComponent<CanvasScaler>();
        scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution = new Vector2(1920f, 1080f);
        scaler.matchWidthOrHeight = 0.5f;
        card = go.GetComponent<CanvasGroup>();
        card.blocksRaycasts = false;
        card.alpha = 0f;

        // Low on the screen: the gate he came through fills the top.
        title = Label("Title", TitleAt, 104f);
        line = Child("Line", LineAt, new Vector2(0f, 3f));
        line.gameObject.AddComponent<Image>().raycastTarget = false;
        under = Label("Under", UnderAt, 32f);
        under.color = new Color(1f, 0.95f, 0.86f);
    }

    private RectTransform Child(string name, float y, Vector2 size) {
        var t = (RectTransform)new GameObject(name, typeof(RectTransform)).transform;
        t.SetParent(card.transform, false);
        t.anchoredPosition = new Vector2(0f, y);
        t.sizeDelta = size;
        return t;
    }

    private TextMeshProUGUI Label(string name, float y, float size) {
        var l = Child(name, y, new Vector2(1800f, size * 1.5f)).gameObject.AddComponent<TextMeshProUGUI>();
        DotLetters.Set(l, size);
        l.alignment = TextAlignmentOptions.Center;
        l.textWrappingMode = TextWrappingModes.NoWrap;
        l.raycastTarget = false;
        return l;
    }
}
