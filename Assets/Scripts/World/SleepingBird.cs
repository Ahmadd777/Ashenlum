using System.Collections;
using UnityEngine;

// The bird that is given life. She breathes in her sleep and twitches when he comes near. He strikes the cold roots: the heat runs along the
// root on the floor to her, she lifts her head and looks at him, and stays like that, still dark, until he wakes her. Then she stays awake.
// Never mirrored: the side she looks to is in the pictures.
public class SleepingBird : MonoBehaviour {
    [SerializeField] private TimedClips clips;
    [SerializeField] private SleeperBreath breath;
    [SerializeField] private string lampId = "ember_bird";

    [Header("The root on the floor")]
    [SerializeField] private SpriteRenderer root;
    [SerializeField] private Sprite cold;
    [SerializeField] private Sprite[] heat;
    [SerializeField] private float heatEach = 0.05f;
    [SerializeField] private Sprite[] hot;
    [SerializeField] private float hotEach = 0.9f;

    [SerializeField] private float near = 5f, heardFrom = 14f, lostFrom = 20f;
    // After a wake to the right she goes on from where she looks right.
    private const float AwakeRight = 5.69f, AfterTwitch = 2.5f;

    private Transform hero;
    private bool closeBy, heating, given;

    private void OnEnable() {
        HungryLamp.Fed += OnFed;
        LampSleeper.ColdStruck += OnStruck;
    }

    private void OnDisable() {
        HungryLamp.Fed -= OnFed;
        LampSleeper.ColdStruck -= OnStruck;
        heating = false;
    }

    private void Start() {
        given = HungryLamp.IsLit(lampId);
        clips.Play(given ? "awake" : "sleep");
    }

    private bool Asleep => clips.Playing is "sleep" or "twitch";

    // A blow never begins an answer anew while one runs: he strikes faster than she moves, and nobody ever saw it.
    private void OnStruck(string id, Vector2 at) {
        if (id != lampId || given || heating) return;
        if (Asleep) StartCoroutine(Hears());
        else if (clips.Playing == "listen") {
            breath.Hush(0.08f);
            clips.Play("stir_again");
            SoundManager.PlayFrom(SoundId.SleeperTwitch, transform.position);
        }
    }

    private IEnumerator Hears() {
        heating = true;
        foreach (Sprite s in heat) {
            root.sprite = s;
            yield return new WaitForSeconds(heatEach);
        }
        root.sprite = cold;
        heating = false;
        if (given) yield break;
        breath.Hush(0.08f);
        clips.Play("stir");
        SoundManager.PlayFrom(SoundId.SleeperStir, transform.position);
    }

    private void OnFed(string id) {
        if (id == lampId && !given) StartCoroutine(Wakes());
    }

    private IEnumerator Wakes() {
        given = true;
        // Her head is on its way: cut there she would jump.
        while (clips.Playing == "stir" && !clips.Done) yield return null;
        bool heard = clips.Playing is "stir" or "stir_again" or "listen", right = hero != null && hero.position.x > transform.position.x;
        breath.Hush(0.08f);
        clips.Play("wake" + (heard ? "_heard" : "") + (right ? "_right" : ""));
        yield return new WaitForSeconds(0.6f);
        SoundManager.PlayFrom(SoundId.BirdFeathers, transform.position);
    }

    private void Update() {
        if (hero == null) {
            GameObject p = GameObject.FindGameObjectWithTag("Player");
            if (p == null) return;
            hero = p.transform;
        }
        if (given) {
            if (root != null && hot.Length > 0) root.sprite = hot[(int)(Time.time / hotEach) % hot.Length];
            if (clips.Playing.StartsWith("wake") && clips.Done) clips.Play("awake", clips.Playing.EndsWith("right") ? AwakeRight : 0f);
            return;
        }

        float far = Vector2.Distance(hero.position, transform.position);
        switch (clips.Playing) {
            case "sleep":
                if (far < near && !closeBy && !heating) {
                    breath.Hush(0.45f);
                    clips.Play("twitch");
                    SoundManager.PlayFrom(SoundId.SleeperTwitch, transform.position);
                } else if (far < heardFrom && !breath.Breathing) {
                    clips.Play("sleep", 0f);
                    breath.Breathe(hero, 0f, false);
                } else if (far > lostFrom && breath.Breathing) breath.Hush(0.3f);
                break;
            case "twitch":
                if (!clips.Done) break;
                clips.Play("sleep", AfterTwitch);
                breath.Breathe(hero, AfterTwitch, false);
                break;
            case "stir" or "stir_again":
                if (!clips.Done) break;
                clips.Play("listen");
                breath.Breathe(hero, 0f, true);
                break;
        }
        closeBy = far < near;
    }
}
