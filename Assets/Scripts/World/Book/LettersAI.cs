using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// Four letters that have got up out of their line. They run about until he comes, then they stand in a row and become a word, and they do
// what the word says. Whoever reads is warned. When some of them are gone the word has holes, and fewer do it.
public class LettersAI : MonoBehaviour, IRespawnReset {
    [System.Serializable] private class Shape { public string sign; public Sprite[] looks; }

    [SerializeField] private Letter[] letters;
    [SerializeField] private Shape[] shapes;
    [SerializeField] private LayerMask groundLayers;
    [SerializeField] private float sight = 12f, trots = 3f, runs = 11f, between = 2f, reads = 0.95f, breath = 1.3f, stands = 7.5f;

    private static readonly string[] Words = { "JUMP", "BITE", "HIDE" };

    private readonly Dictionary<char, Sprite[]> art = new();
    private readonly List<Letter> row = new();
    private Transform player;
    private Vector2 home;
    private float left, right;
    private int last = -1;
    private string id;

    private void Awake() {
        home = transform.position;
        foreach (Shape s in shapes) art[s.sign[0]] = s.looks;
        // How far their line goes.
        left = right = home.x;
        while (left > home.x - 18f && Solid(left - 0.5f)) left -= 0.5f;
        while (right < home.x + 18f && Solid(right + 0.5f)) right += 0.5f;
        left += 0.6f;
        right -= 0.6f;
    }

    private bool Solid(float x) => Physics2D.Raycast(new Vector2(x, home.y + 0.6f), Vector2.down, 1.2f, groundLayers);

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) player = p.transform;
        id = GetComponent<PersistentObject>()?.Id;
        // Dead until the next rest, like everybody else here.
        if (!string.IsNullOrEmpty(id) && GameManager.Instance != null && GameManager.Instance.activeRun.temporaryRemoved.Contains(id)) { foreach (Letter l in letters) l.Gone(); return; }
        ResetForRespawn();
    }

    public void ResetForRespawn() {
        StopAllCoroutines();
        for (int i = 0; i < letters.Length; i++) {
            letters[i].Rise(Words[0][i]);
            letters[i].x = Mathf.Clamp(home.x + (i - 1.5f) * between, left, right);
        }
        StartCoroutine(Live());
    }

    private bool Comes => player != null && player.position.x > left - 4f && player.position.x < right + 4f && Mathf.Abs(player.position.y - home.y) < 5f && Mathf.Abs(player.position.x - Middle()) < sight;

    private float Middle() {
        float sum = 0f;
        int n = 0;
        foreach (Letter l in letters) if (l.Alive) { sum += l.x; n++; }
        return n > 0 ? sum / n : home.x;
    }

    private bool Any() {
        foreach (Letter l in letters) if (l.Alive) return true;
        return false;
    }

    private IEnumerator Live() {
        yield return null;
        while (Any()) {
            yield return Trot();
            if (!Any()) break;
            int word = Random.Range(0, Words.Length - 1);
            if (word >= last && last >= 0) word++;
            if (last < 0) word = 0;
            last = word;
            yield return Spell(Words[word]);
            if (word == 0) yield return Leap(); else if (word == 1) yield return Rush(); else yield return Hide();
            // Out of breath, and in reach.
            for (float t = 0f; t < breath; t += Time.deltaTime) { foreach (Letter l in letters) Pose(l, 0, t * 4f); yield return null; }
        }
        if (!string.IsNullOrEmpty(id) && GameManager.Instance != null) GameManager.Instance.activeRun.temporaryRemoved.Add(id);
    }

    private IEnumerator Trot() {
        var to = new float[letters.Length];
        for (int i = 0; i < to.Length; i++) to[i] = letters[i].x;
        while (!Comes && Any()) {
            for (int i = 0; i < letters.Length; i++) {
                Letter l = letters[i];
                if (Mathf.Abs(to[i] - l.x) < 0.1f) { l.clock -= Time.deltaTime; if (l.clock <= 0f) { to[i] = Mathf.Clamp(home.x + Random.Range(-5f, 5f), left, right); l.clock = Random.Range(0.3f, 1.4f); } } else Step(l, to[i], trots);
            }
            yield return null;
        }
    }

    // They run to their places, on the side they are on already, and turn into the word on the way.
    private IEnumerator Spell(string word) {
        row.Clear();
        foreach (Letter l in letters) row.Add(l);
        row.Sort((a, b) => a.x.CompareTo(b.x));
        float side = Middle() < player.position.x ? -1f : 1f, half = (row.Count - 1) * between * 0.5f, at = player.position.x + side * stands;
        // No room on that side: then the other one.
        if (at - half < left || at + half > right) { float other = player.position.x - side * stands; if (other - half >= left && other + half <= right) at = other; }
        at = Mathf.Clamp(at, Mathf.Min(left + half, home.x), Mathf.Max(right - half, home.x));
        for (float t = 0f; t < 1.4f; t += Time.deltaTime) {
            bool there = true;
            for (int i = 0; i < row.Count; i++) { float x = Mathf.Clamp(at + (i - 1.5f) * between, left, right); if (Mathf.Abs(row[i].x - x) > 0.05f) { Step(row[i], x, runs); if (row[i].Alive) there = false; } }
            if (there) break;
            yield return null;
        }
        SoundManager.PlayFrom(SoundId.EnemyTell, new Vector2(at, home.y));
        for (int i = 0; i < row.Count; i++) if (row[i].Alive) row[i].sign = word[i];
        for (float t = 0f; t < reads; t += Time.deltaTime) {
            // One after the other they jump up, so the eye goes along the word.
            for (int i = 0; i < row.Count; i++) { float k = Mathf.Clamp01((t - i * 0.09f) / 0.26f); row[i].up = row[i].Alive ? 4f * k * (1f - k) * 0.9f : row[i].up; Pose(row[i], k <= 0f ? 0 : k < 1f ? 5 : 4, 0f); }
            yield return null;
        }
    }

    // JUMP: each of them in an arc onto the place where he is.
    private IEnumerator Leap() {
        var order = new List<Letter>(row);
        order.Sort((a, b) => Mathf.Abs(a.x - player.position.x).CompareTo(Mathf.Abs(b.x - player.position.x)));
        int going = 0;
        foreach (Letter l in order) {
            if (!l.Alive) continue;
            going++;
            StartCoroutine(Arc(l, () => going--));
            yield return new WaitForSeconds(0.24f);
        }
        while (going > 0) yield return null;
    }

    private IEnumerator Arc(Letter l, System.Action done) {
        float from = l.x, to = Mathf.Clamp(player.position.x, left, right);
        SoundManager.PlayFrom(SoundId.Jump, l.transform.position);
        for (float t = 0f; t < 0.62f && l.Alive; t += Time.deltaTime) {
            float k = t / 0.62f;
            l.x = Mathf.Lerp(from, to, k);
            l.up = 4f * k * (1f - k) * 4.2f;
            // Only on the way down.
            l.Bites(k > 0.5f);
            Pose(l, 5, 0f);
            yield return null;
        }
        l.Bites(false);
        if (l.Alive) l.up = 0f;
        done();
    }

    // BITE: all of them along the ground, through where he stands.
    private IEnumerator Rush() {
        float way = Middle() < player.position.x ? 1f : -1f;
        SoundManager.PlayFrom(SoundId.EnemyLunge, new Vector2(Middle(), home.y));
        foreach (Letter l in row) l.Bites(true);
        for (float t = 0f; t < 1.05f; t += Time.deltaTime) {
            foreach (Letter l in row) if (l.Alive) { l.x = Mathf.Clamp(l.x + way * 13f * Time.deltaTime, left, right); l.up = Mathf.Abs(Mathf.Sin((t + l.x) * 9f)) * 0.3f; Pose(l, (int)(t * 16f) % 2 == 0 ? 4 : 5, 0f); }
            yield return null;
        }
        foreach (Letter l in row) { l.Bites(false); if (l.Alive) l.up = 0f; }
    }

    // HIDE: into the line, and up again under his feet. The flat letter is there first.
    private IEnumerator Hide() {
        for (float t = 0f; t < 0.25f; t += Time.deltaTime) { foreach (Letter l in row) Pose(l, 3, 0f); yield return null; }
        foreach (Letter l in row) l.Under(true);
        yield return new WaitForSeconds(0.35f);
        int going = 0;
        foreach (Letter l in row) {
            if (!l.Alive) continue;
            going++;
            StartCoroutine(Up(l, () => going--));
            yield return new WaitForSeconds(0.42f);
        }
        while (going > 0) yield return null;
    }

    private IEnumerator Up(Letter l, System.Action done) {
        l.x = Mathf.Clamp(player.position.x, left, right);
        l.Under(false);
        for (float t = 0f; t < 0.56f && l.Alive; t += Time.deltaTime) { Pose(l, 3, 0f); l.Look.color = Mathf.Repeat(t, 0.14f) < 0.07f ? new Color(1f, 0.45f, 0.4f) : Color.white; yield return null; }
        if (l.Alive) l.Look.color = Color.white;
        SoundManager.PlayFrom(SoundId.EnemyLunge, l.transform.position);
        for (float t = 0f; t < 0.42f && l.Alive; t += Time.deltaTime) {
            float k = t / 0.42f;
            l.up = 4f * k * (1f - k) * 2.4f;
            l.Bites(k < 0.6f);
            Pose(l, 5, 0f);
            yield return null;
        }
        l.Bites(false);
        if (l.Alive) l.up = 0f;
        done();
    }

    // A letter turned round is no letter: they run without turning.
    private void Step(Letter l, float to, float speed) {
        if (!l.Alive) return;
        l.x = Mathf.MoveTowards(l.x, to, speed * Time.deltaTime);
        Pose(l, (int)(Time.time * speed * 1.6f + l.x) % 2 == 0 ? 0 : 1, 0f);
    }

    // looks: two steps, in the air, flat, and in red on the ground and in the air while they mean it.
    private void Pose(Letter l, int which, float pant) {
        if (l.Alive) l.Look.sprite = art[l.sign][pant > 0f ? (int)pant % 2 : which];
    }

    private void LateUpdate() {
        foreach (Letter l in letters) {
            if (!l.Alive && l.sign != 0) l.Look.sprite = art[l.sign][3];
            l.transform.position = new Vector3(Mathf.Round(l.x * 16f) / 16f, home.y + Mathf.Round(l.up * 16f) / 16f, 0f);
        }
    }
}
