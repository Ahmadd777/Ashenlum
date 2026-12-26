using System.Collections;
using System.Collections.Generic;
using UnityEngine;

// A line about whoever is walking on it. The book has to write down what he did, it cannot help it. But the Librarian takes him out of it again:
// HE is crossed out, NOBODY goes above. With the Librarian dead the line stays as it is, and so does he.
public class Chronicle : MonoBehaviour {
    [SerializeField] private Sentence line;
    [Tooltip("Which of his deeds is told here: 0 whom he beat last, 1 how often he fell, 2 how long he has walked, 3 the last word, only after the Librarian")]
    [SerializeField] private int deed;
    [SerializeField] private Vector2 near = new(13f, 12f);
    [SerializeField] private float pace = 0.055f;

    private const string Keeper = "HollowLibrarian";

    private Transform hero;
    private bool told, crossed, writing;

    private static bool Free => GameManager.Instance != null && GameManager.Instance.activeRun.defeatedBosses.Contains(Keeper);

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p != null) hero = p.transform;
    }

    private void Update() {
        if (hero == null || writing || told && !(crossed && Free) || deed == 3 && !Free) return;
        Vector2 d = hero.position - transform.position;
        if (Mathf.Abs(d.x) > near.x || Mathf.Abs(d.y) > near.y) return;
        StartCoroutine(Tell());
    }

    private IEnumerator Tell() {
        writing = told = true;
        // In his own fight there is only one who writes.
        if (deed == 3) yield return new WaitForSeconds(2.5f);
        string text = "HE " + Deed();
        yield return line.Write(text, transform.position.x, transform.position.y, pace);
        crossed = !Free;
        if (crossed) {
            yield return new WaitForSeconds(0.45f);
            yield return line.Cross(text, 0, 2, 0.22f);
            yield return new WaitForSeconds(0.15f);
            yield return line.Above("NOBODY", pace);
        }
        writing = false;
    }

    private string Deed() {
        GameManager game = GameManager.Instance;
        switch (deed) {
            case 0:
                HashSet<string> beaten = game.activeRun.defeatedBosses;
                // From the last one he can have met to the first.
                foreach ((string id, string what) in new[] { ("MirrorKnight", "BROKE THE MIRROR"), ("HarpyMatriarch", "KILLED THE OLD MOTHER"), ("ForgeWarden", "STOPPED THE ENGINE"), ("MireMother", "FED THE LAMP EATER"),
                                                             ("FirstGardener", "BURIED THE GARDENER"), ("Weigher", "BROKE THE SCALES") })
                    if (beaten.Contains(id)) return what;
                return "CAME AT NIGHT";
            case 1:
                int falls = game.Deaths;
                return falls == 0 ? "NEVER FELL" : falls == 1 ? "FELL ONCE" : falls < 100 ? $"FELL {Words(falls)} TIMES" : "FELL AND FELL";
            case 2:
                int minutes = (int)(game.activeRun.runTime / 60.0), hours = minutes / 60;
                return hours >= 100 ? "NEVER SLEPT" : hours > 1 ? $"WALKED {Words(hours)} HOURS" : hours == 1 ? "WALKED ONE HOUR" : minutes > 1 ? $"WALKED {Words(minutes)} MINUTES" : "WALKED IN THE DARK";
            default:
                return "WAS HERE";
        }
    }

    private static readonly string[] Small = { "NO", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE", "TEN", "ELEVEN", "TWELVE", "THIRTEEN", "FOURTEEN", "FIFTEEN", "SIXTEEN", "SEVENTEEN", "EIGHTEEN", "NINETEEN" };
    private static readonly string[] Tens = { "", "", "TWENTY", "THIRTY", "FORTY", "FIFTY", "SIXTY", "SEVENTY", "EIGHTY", "NINETY" };
    private static string Words(int n) => n < 20 ? Small[n] : n % 10 == 0 ? Tens[n / 10] : Tens[n / 10] + " " + Small[n % 10];
}
