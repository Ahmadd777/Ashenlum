using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;

// The map screen: M, or View held down on a pad. It draws the true outline of every room the player
// has been in, and where he stands. Built from code and spawned by GamepadSupport, so no scene has
// to know about it.
public class MapUI : MonoBehaviour {
    public static bool IsOpen { get; private set; }

    [SerializeField] private Vector2 space = new Vector2(1640f, 760f);
    [SerializeField] private float maxTile = 9f;

    [Header("Colours")]
    [SerializeField] private Color visited = new Color(0.17f, 0.22f, 0.4f, 1f);
    [SerializeField] private Color current = new Color(0.27f, 0.35f, 0.6f, 1f);
    [SerializeField] private Color charted = new Color(0.12f, 0.14f, 0.22f, 0.75f);
    [SerializeField] private Color outline = new Color(0.62f, 0.71f, 1f, 1f);
    [SerializeField] private Color rest = new Color(0.55f, 0.9f, 1f);
    [SerializeField] private Color door = new Color(1f, 1f, 1f, 0.9f);
    [SerializeField] private Color shop = new Color(1f, 0.8f, 0.4f);
    [SerializeField] private Color lamp = new Color(0.85f, 0.96f, 0.42f);
    [SerializeField] private Color lampDead = new Color(0.45f, 0.5f, 0.6f);
    [SerializeField] private Color shade = new Color(0.8f, 0.5f, 1f);

    private MapData data;
    private GameObject panel;
    private RawImage picture;
    private RectTransform marks, you;
    private GameObject lostSign, lostWords;
    private static readonly Color cloak = new(0.95f, 0.3f, 0.24f);
    private TextMeshProUGUI title, goal, percent, pages, help;
    private GameObject hint;
    private TextMeshProUGUI hintKey, hintText;
    private Texture2D texture;
    private readonly Dictionary<string, Sprite> shapes = new();
    private readonly List<MapData.Area> known = new();
    private int page;
    private float lastMove;

    private static GameRunProfile Run => GameManager.Instance != null && GameManager.Instance.CurrentProfileId >= 0 ? GameManager.Instance.activeRun : null;

    private void Awake() {
        IsOpen = false;
        data = MapData.Loaded;
    }

    // Torn down while open must not leave the game frozen.
    private void OnDisable() {
        if (IsOpen) Close();
    }

    private void Update() {
        Look();
        ShowHint();
        if (GameInput.MapPressed) {
            if (IsOpen) Close();
            else Open();
            return;
        }
        if (!IsOpen) return;
        if (GameInput.CancelPressed) { Close(); return; }

        float x = GameInput.Move().x;
        if (x != 0f && lastMove == 0f && known.Count > 1) {
            page = (page + (x > 0f ? 1 : known.Count - 1)) % known.Count;
            Draw();
        }
        lastMove = x;

        // Unscaled: time is stopped while the map is open.
        if (you.gameObject.activeSelf) you.localScale = Vector3.one * (1f + 0.25f * Mathf.Sin(Time.unscaledTime * 6f));
    }

    public void Open() {
        if (IsOpen || UIState.Busy || Run == null || data == null) return;
        if (panel == null) Build();

        string here = SceneManager.GetActiveScene().name;
        known.Clear();
        foreach (MapData.Area a in data.areas)
            if (a.scene == here || Explored(a) > 0 || Run.ownedAreaMaps.Contains(a.scene)) known.Add(a);
        if (known.Count == 0) return;
        page = Mathf.Max(0, known.FindIndex(a => a.scene == here));

        IsOpen = true;
        Run.seenEvents.Add(Used);
        lastMove = GameInput.Move().x;
        panel.SetActive(true);
        Draw();
        SoundManager.Play(SoundId.Paper);
        TimeManager.Freeze(this);
    }

    public void Close() {
        if (!IsOpen) return;
        IsOpen = false;
        if (panel != null) panel.SetActive(false);
        SoundManager.Play(SoundId.Paper);
        TimeManager.Release(this);
    }

    private const string Used = "map_used";

    // The map's button stands on the screen until he has used it once: nobody finds a key he is never told about.
    private void ShowHint() {
        bool show = Run != null && !Run.seenEvents.Contains(Used) && data != null && !UIState.Busy && !Notification.Showing && data.Find(SceneManager.GetActiveScene().name) != null;
        if (hint == null) {
            if (!show) return;
            BuildHint();
        }
        if (hint.activeSelf != show) hint.SetActive(show);
        if (!show) return;
        hintKey.text = GameInput.UsingGamepad ? "View" : "M";
        hintText.text = GameInput.UsingGamepad ? "Map (hold)" : "Map";
    }

    private static int Explored(MapData.Area a) {
        int n = 0;
        foreach (MapData.Room r in a.rooms) if (Run.visitedRooms.Contains(r.id)) n++;
        return n;
    }

    private float lookAt;

    // What he passed is known, piece by piece.
    private void Look() {
        if (Time.time < lookAt || Run == null || data == null || GameManager.Instance.IsLoading) return;
        lookAt = Time.time + 0.3f;
        MapData.Area area = data.Find(SceneManager.GetActiveScene().name);
        GameObject player = area != null ? GameObject.FindGameObjectWithTag("Player") : null;
        if (player != null && area.IsWide(RoomNear(area, player.transform.position))) GameManager.Instance.VisitPieces(area.scene, player.transform.position);
    }

    private static bool Known(MapData.Area area, bool[] seen, int room, Vector2 at) =>
        room >= 0 && seen[room] && (!area.IsWide(room) || Run.visitedRooms.Contains(MapData.PieceId(area.scene, at)));

    // DRAWING

    private void Draw() {
        MapData.Area area = known[page];
        bool charts = Run.ownedAreaMaps.Contains(area.scene);
        GameObject player = GameObject.FindGameObjectWithTag("Player");
        bool here = player != null && SceneManager.GetActiveScene().name == area.scene;
        int inside = here ? RoomNear(area, player.transform.position) : -1;

        var seen = new bool[area.rooms.Count];
        for (int i = 0; i < seen.Length; i++) seen[i] = i == inside || Run.visitedRooms.Contains(area.rooms[i].id);

        Paint(area, seen, charts, inside);

        float tile = Mathf.Min(maxTile, space.x / area.bounds.width, space.y / area.bounds.height);
        var size = new Vector2(area.bounds.width, area.bounds.height) * tile;
        picture.rectTransform.sizeDelta = size;
        marks.sizeDelta = size;

        for (int i = marks.childCount - 1; i >= 0; i--) if (marks.GetChild(i) != you) Destroy(marks.GetChild(i).gameObject);
        foreach (MapData.Mark m in area.marks) {
            if (!string.IsNullOrEmpty(m.once) && !GameManager.Instance.HasSeenEvent(m.once)) continue;
            int room = RoomNear(area, m.at);
            if (m.secret && (room < 0 || !Known(area, seen, room, m.at))) continue;
            // Ways out are always drawn, even in the dark: they are what a lost player is looking for.
            if (m.kind != MapData.MarkKind.Door && (room < 0 || !Known(area, seen, room, m.at) && !charts)) continue;
            switch (m.kind) {
                case MapData.MarkKind.Rest: Icon("diamond", rest, 26f, area, m.at, tile); break;
                case MapData.MarkKind.Door: Way(area, m, tile); break;
                case MapData.MarkKind.Shop: Icon("square", shop, 20f, area, m.at, tile); break;
                case MapData.MarkKind.Lamp: Icon("dot", HungryLamp.IsLit(m.id) ? lamp : lampDead, 18f, area, m.at, tile); break;
            }
        }
        if (Run.HasShade && Run.dropScene == area.scene) Icon("dot", shade, 22f, area, Run.dropPosition, tile);

        // Explained only while there is something to go back for.
        lostSign.SetActive(Run.HasShade);
        lostWords.SetActive(Run.HasShade);

        you.gameObject.SetActive(here);
        if (here) { Place(you, area, player.transform.position, tile); you.SetAsLastSibling(); }

        int found = 0, all = 0;
        for (int i = 0; i < area.cells.Length; i++) {
            int room = area.cells[i] - 1;
            if (room < 0) continue;
            all++;
            if (Known(area, seen, room, area.bounds.min + new Vector2(i % area.bounds.width + 0.5f, i / area.bounds.width + 0.5f))) found++;
        }
        title.text = area.title;
        // Whoever is lost opens the map, and some press through the one who told him why he climbs.
        goal.enabled = GameManager.Instance != null && GameManager.Instance.activeRun != null && GameManager.Instance.HasSeenEvent("told_goal");
        percent.text = $"{Mathf.FloorToInt(100f * found / Mathf.Max(1, all))}% explored";
        help.text = GameInput.UsingGamepad ? "Left / Right   other regions        B   close" : "A / D   other regions        M   close";
        pages.text = known.Count > 1 ? $"<   {page + 1} / {known.Count}   >" : "";
    }

    private void Paint(MapData.Area area, bool[] seen, bool charts, int inside) {
        int w = area.bounds.width, h = area.bounds.height;
        // Three pixels a tile: enough for a clean outline without a huge texture.
        const int S = 3;
        if (texture != null) Destroy(texture);
        texture = new Texture2D(w * S, h * S, TextureFormat.RGBA32, false) { filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp };
        var px = new Color32[w * S * h * S];
        var met = new bool[w * h];
        for (int i = 0; i < met.Length; i++) met[i] = Known(area, seen, area.cells[i] - 1, area.bounds.min + new Vector2(i % w + 0.5f, i / w + 0.5f));

        int Cell(int x, int y) {
            if (x < 0 || y < 0 || x >= w || y >= h) return -1;
            int r = area.cells[y * w + x] - 1;
            return r >= 0 && (met[y * w + x] || charts) ? r : -1;
        }

        for (int y = 0; y < h; y++)
            for (int x = 0; x < w; x++) {
                int r = Cell(x, y);
                if (r < 0) continue;
                bool was = met[y * w + x];
                // A wide place is not "here" as a whole: the dot says where he is.
                Color fill = r == inside && !area.IsWide(r) ? current : was ? visited : charted;
                Color edge = was ? outline : new Color(outline.r, outline.g, outline.b, 0.35f);
                bool left = Cell(x - 1, y) < 0, right = Cell(x + 1, y) < 0, down = Cell(x, y - 1) < 0, up = Cell(x, y + 1) < 0;
                for (int j = 0; j < S; j++)
                    for (int i = 0; i < S; i++) {
                        bool line = left && i == 0 || right && i == S - 1 || down && j == 0 || up && j == S - 1;
                        px[(y * S + j) * w * S + x * S + i] = line ? edge : fill;
                    }
            }

        texture.SetPixels32(px);
        texture.Apply();
        picture.texture = texture;
    }

    // Standing in a doorway or inside a ledge is still standing in the nearest room.
    private static int RoomNear(MapData.Area area, Vector2 p) {
        int exact = area.RoomAt(p);
        if (exact >= 0) return exact;
        int best = -1;
        float nearest = 8f;
        for (int i = 0; i < area.rooms.Count; i++) {
            Rect r = area.rooms[i].area;
            var on = new Vector2(Mathf.Clamp(p.x, r.xMin, r.xMax), Mathf.Clamp(p.y, r.yMin, r.yMax));
            float d = Vector2.Distance(on, p);
            if (d < nearest) { nearest = d; best = i; }
        }
        return best;
    }

    private void Icon(string shape, Color color, float size, MapData.Area area, Vector2 at, float tile) =>
        Place(Shape(marks, shape, color, size), area, at, tile);

    // A door carries the name and the colour of the place behind it, written towards the middle of the map.
    private void Way(MapData.Area area, MapData.Mark m, float tile) {
        Color color = string.IsNullOrEmpty(m.id) ? door : Color.Lerp(DoorSign.TintOf(m.id), Color.white, 0.2f);
        Icon("ring", color, 26f, area, m.at, tile);
        if (string.IsNullOrEmpty(m.id)) return;
        bool left = m.at.x < area.bounds.center.x;
        TextMeshProUGUI l = Label(marks, Vector2.zero, 24f, left ? TextAlignmentOptions.Left : TextAlignmentOptions.Right, 300f);
        l.text = MapData.TitleOf(m.id);
        l.color = color;
        Place(l.rectTransform, area, m.at, tile);
        l.rectTransform.anchoredPosition += new Vector2(left ? 170f : -170f, 34f);
    }

    private static void Place(RectTransform t, MapData.Area area, Vector2 at, float tile) {
        t.anchorMin = t.anchorMax = Vector2.zero;
        t.anchoredPosition = (at - area.bounds.min) * tile;
    }

    // BUILDING

    private void BuildHint() {
        Transform canvas = Screen("MapHintCanvas", 40);
        // Lower right and small: the picture belongs to the room. One black dot (3 units) around the key, like everything else on the screen.
        RectTransform box = Rect(canvas, "Map hint", new Vector2(-96f, 42f), Vector2.zero);
        box.anchorMin = box.anchorMax = new Vector2(1f, 0f);
        hint = box.gameObject;
        var edge = Rect(box, "Edge", new Vector2(-27f, 0f), new Vector2(45f, 36f)).gameObject.AddComponent<Image>();
        edge.color = new Color(0.66f, 0.61f, 0.53f);
        edge.raycastTarget = false;
        var cap = Rect(box, "Key", new Vector2(-27f, 0f), new Vector2(39f, 30f)).gameObject.AddComponent<Image>();
        cap.color = new Color(0.05f, 0.045f, 0.06f);
        cap.raycastTarget = false;
        hintKey = Label(cap.transform, Vector2.zero, 19f, TextAlignmentOptions.Center, 64f);
        hintText = Label(box, new Vector2(84f, 0f), 19f, TextAlignmentOptions.Left, 160f);
        hintKey.color = hintText.color = new Color(1f, 1f, 1f, 0.8f);
    }

    private Transform Screen(string name, int order) {
        var canvasGo = new GameObject(name);
        canvasGo.transform.SetParent(transform, false);
        var canvas = canvasGo.AddComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        canvas.sortingOrder = order;
        var scaler = canvasGo.AddComponent<CanvasScaler>();
        scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution = new Vector2(1920f, 1080f);
        scaler.matchWidthOrHeight = 0.5f;
        return canvasGo.transform;
    }

    private void Build() {
        panel = Rect(Screen("MapCanvas", 900), "Panel", Vector2.zero, Vector2.zero).gameObject;
        var full = (RectTransform)panel.transform;
        full.anchorMin = Vector2.zero;
        full.anchorMax = Vector2.one;
        var back = panel.AddComponent<Image>();
        back.color = new Color(0.02f, 0.025f, 0.05f, 0.995f);

        picture = Rect(full, "Picture", new Vector2(0f, -10f), space).gameObject.AddComponent<RawImage>();
        picture.raycastTarget = false;
        marks = Rect(full, "Marks", new Vector2(0f, -10f), space);
        you = Shape(marks, "dot", new Color(1f, 0.95f, 1f), 20f);
        // Red like his feathers. Violet means lost lumens.
        Shape(you, "ring", cloak, 36f);

        title = Label(full, new Vector2(0f, 470f), 54f, TextAlignmentOptions.Center, 1200f);
        goal = Label(full, new Vector2(0f, 384f), 28f, TextAlignmentOptions.Center, 1200f);
        goal.text = "Your daughter is freezing. Bring back the fire.";
        percent = Label(full, new Vector2(0f, 422f), 26f, TextAlignmentOptions.Center, 600f);
        percent.color = new Color(1f, 1f, 1f, 0.6f);
        pages = Label(full, new Vector2(700f, 470f), 30f, TextAlignmentOptions.Right, 400f);

        // What each sign means, in the order a lost player looks for them.
        float x = -640f;
        foreach ((string shape, Color color, string text) in new[] { ("dot", new Color(1f, 0.95f, 1f), "You"), ("diamond", rest, "Rest"), ("ring", door, "Way out"), ("square", shop, "Shop"), ("dot", lamp, "Lamp"), ("dot", shade, "Lost lumens") }) {
            RectTransform sign = Shape(full, shape, color, text == "You" ? 16f : 22f);
            sign.anchoredPosition = new Vector2(x, -480f);
            if (text == "You") Shape(sign, "ring", cloak, 29f);
            TextMeshProUGUI l = Label(full, new Vector2(x + 128f, -480f), 26f, TextAlignmentOptions.Left, 210f);
            l.text = text;
            if (text == "Lost lumens") { lostSign = sign.gameObject; lostWords = l.gameObject; }
            x += 240f;
        }
        help = Label(full, new Vector2(0f, -522f), 24f, TextAlignmentOptions.Center, 1200f);
        help.color = new Color(1f, 1f, 1f, 0.6f);
        panel.SetActive(false);
    }

    private static RectTransform Rect(Transform parent, string name, Vector2 at, Vector2 size) {
        var go = new GameObject(name, typeof(RectTransform));
        var t = (RectTransform)go.transform;
        t.SetParent(parent, false);
        t.anchoredPosition = at;
        t.sizeDelta = size;
        return t;
    }

    private TextMeshProUGUI Label(Transform parent, Vector2 at, float size, TextAlignmentOptions align, float width) {
        var l = Rect(parent, "Label", at, new Vector2(width, size * 1.6f)).gameObject.AddComponent<TextMeshProUGUI>();
        DotLetters.Set(l, size);
        l.alignment = align;
        l.raycastTarget = false;
        l.enableWordWrapping = false;
        return l;
    }

    private RectTransform Shape(Transform parent, string shape, Color color, float size) {
        RectTransform t = Rect(parent, shape, Vector2.zero, new Vector2(size, size));
        var img = t.gameObject.AddComponent<Image>();
        img.sprite = ShapeSprite(shape);
        img.color = color;
        img.raycastTarget = false;
        return t;
    }

    private Sprite ShapeSprite(string shape) {
        if (shapes.TryGetValue(shape, out Sprite s) && s != null) return s;
        const int N = 48;
        var tex = new Texture2D(N, N, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp };
        for (int y = 0; y < N; y++)
            for (int x = 0; x < N; x++) {
                float u = Mathf.Abs((x + 0.5f) / N * 2f - 1f), v = Mathf.Abs((y + 0.5f) / N * 2f - 1f);
                float round = Mathf.Sqrt(u * u + v * v);
                float outside = shape == "diamond" ? u + v - 0.95f : shape == "square" ? Mathf.Max(u, v) - 0.8f : shape == "ring" ? Mathf.Abs(round - 0.78f) - 0.16f : round - 0.92f;
                tex.SetPixel(x, y, new Color(1f, 1f, 1f, Mathf.Clamp01(-outside * N * 0.5f)));
            }
        tex.Apply();
        return shapes[shape] = Sprite.Create(tex, new Rect(0, 0, N, N), new Vector2(0.5f, 0.5f));
    }
}
