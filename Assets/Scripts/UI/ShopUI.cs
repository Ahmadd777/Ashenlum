using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

public class ShopUI : MonoBehaviour {
    public static ShopUI Instance { get; private set; }
    public static bool IsOpen { get; private set; }

    [SerializeField] private GameObject shopPanel;
    [SerializeField] private Transform slotParent;
    [SerializeField] private ShopSlotUI slotPrefab;
    [SerializeField] private LumenUI lumenUI;

    // As many rows as the frame holds; the rest wait on the next page.
    [SerializeField] private int rowsPerPage = 3;
    [SerializeField] private float pagerY = -300f;

    private int page;
    private RectTransform pager;
    private TextMeshProUGUI pagerText;
    private int Pages => Mathf.Max(1, (lines.Count + rowsPerPage - 1) / rowsPerPage);

    private readonly List<ShopSlotUI> spawned = new();
    // Filtered at open: BuildList skipped blanks, Refresh did not, and the rows drifted.
    private readonly List<ShopEntry> lines = new();

    private void Awake() {
        if (Instance != null && Instance != this) {
            Destroy(gameObject);
            return;
        }
        Instance = this;
        IsOpen = false;

        if (shopPanel != null) shopPanel.SetActive(false);
    }

    private void OnDestroy() {
        if (Instance == this) Instance = null;
    }

    private void OnDisable() {
        if (!IsOpen) return;

        IsOpen = false;
        lumenUI?.Hide();
        TimeManager.Release(this);
    }

    private void Update() {
        if (!IsOpen) return;
        if (GameInput.CancelPressed) { Close(); return; }

        float wheel = Input.mouseScrollDelta.y;
        if (wheel != 0f) Turn(wheel < 0f ? 1 : -1);
    }

    public void Open(ShopEntry[] entries) {
        if (IsOpen) return;

        lines.Clear();
        if (entries != null)
            foreach (ShopEntry entry in entries)
                if (entry != null && entry.good != null) lines.Add(entry);

        // What can still be bought comes first.
        GameRunProfile run = GameManager.Instance.activeRun;
        var sold = lines.FindAll(l => l.SoldOut(run));
        lines.RemoveAll(l => sold.Contains(l));
        lines.AddRange(sold);
        page = 0;

        IsOpen = true;
        if (shopPanel != null) shopPanel.SetActive(true);
        lumenUI?.Show();

        BuildList();
        Refresh();

        TimeManager.Freeze(this);
    }

    public void Close() {
        if (!IsOpen) return;

        IsOpen = false;
        if (shopPanel != null) shopPanel.SetActive(false);
        lumenUI?.Hide();

        TimeManager.Release(this);
    }

    private void BuildList() {
        for (int i = slotParent.childCount - 1; i >= 0; i--)
            Destroy(slotParent.GetChild(i).gameObject);
        spawned.Clear();

        for (int i = page * rowsPerPage; i < lines.Count && i < (page + 1) * rowsPerPage; i++)
            spawned.Add(Instantiate(slotPrefab, slotParent));

        ShowPager();
    }

    private void Turn(int by) {
        if (Pages < 2) return;
        page = (page + by + Pages) % Pages;
        SoundManager.Play(SoundId.UIClick);
        BuildList();
        Refresh();
    }

    // Two arrows and a count under the rows, made here so the prefab stays as it is.
    private void ShowPager() {
        if (pager == null) {
            pager = NewRect(slotParent.parent, "Pager", new Vector2(0f, pagerY), new Vector2(400f, 60f));
            pagerText = NewText(pager, Vector2.zero, "");
            Arrow("<", -110f, -1);
            Arrow(">", 110f, 1);
        }
        pager.gameObject.SetActive(Pages > 1);
        pagerText.text = $"{page + 1} / {Pages}";
    }

    private void Arrow(string sign, float x, int by) {
        TextMeshProUGUI t = NewText(pager, new Vector2(x, 0f), sign);
        t.raycastTarget = true;
        var button = t.gameObject.AddComponent<Button>();
        button.targetGraphic = t;
        button.onClick.AddListener(() => Turn(by));
    }

    private TextMeshProUGUI NewText(Transform parent, Vector2 at, string text) {
        var t = NewRect(parent, "Text", at, new Vector2(90f, 60f)).gameObject.AddComponent<TextMeshProUGUI>();
        TMP_Text like = slotPrefab.GetComponentInChildren<TMP_Text>(true);
        if (like != null) t.font = like.font;
        t.fontSize = 34f;
        t.alignment = TextAlignmentOptions.Center;
        t.raycastTarget = false;
        t.text = text;
        return t;
    }

    private static RectTransform NewRect(Transform parent, string name, Vector2 at, Vector2 size) {
        var rect = (RectTransform)new GameObject(name, typeof(RectTransform)).transform;
        rect.SetParent(parent, false);
        rect.anchoredPosition = at;
        rect.sizeDelta = size;
        return rect;
    }

    private void Refresh() {
        var run = GameManager.Instance.activeRun;

        for (int i = 0; i < spawned.Count; i++)
            spawned[i].Bind(lines[page * rowsPerPage + i], run, Buy);
    }

    private void Buy(ShopEntry entry, int quantity) {
        var run = GameManager.Instance.activeRun;
        int before = run.lumens;

        // One at a time, re-checking each step - a rising price can stop you partway.
        for (int i = 0; i < quantity; i++) {
            int price = entry.good.PriceFor(run);
            if (entry.SoldOut(run) || run.lumens < price) break;

            GameManager.Instance.TakeLumens(price);
            entry.good.Purchase(run);
            run.RecordShopSale(entry.shopId, entry.good.Id);
        }

        if (run.lumens < before) SoundManager.Play(SoundId.Buy);
        GameManager.Instance.MarkDirty();
        Refresh();
    }
}
