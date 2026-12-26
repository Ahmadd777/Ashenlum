using System.Collections;
using UnityEngine;

// From the first step on the ice somebody walked under him, foot against foot. Here it stops. He goes on, and it stays where it is and looks at him.
public class LakeMeeting : MonoBehaviour {
    [SerializeField] private OtherSelf other;
    [SerializeField] private RegionEncounter fight;
    [Tooltip("How far the middle of the still picture lies above the ice")] [SerializeField] private float up = 4.6f;
    [SerializeField] private float from = 184f, to = 200f, apart = 5.5f, patience = 2.6f;

    private Transform hero;
    private PlayerMovement movement;
    private bool met;

    private void Start() {
        GameObject p = GameObject.FindGameObjectWithTag("Player");
        if (p == null) return;
        hero = p.transform;
        movement = p.GetComponent<PlayerMovement>();
        if (!fight.Beaten) return;
        met = true;
        LakeTwins twins = FindFirstObjectByType<LakeTwins>();
        if (twins != null) twins.Warm = true;
    }

    private void Update() {
        if (met || hero == null || other == null || Lake.Here == null || Lake.Here.Turning) return;
        float x = hero.position.x;
        if (x < from || x > to || movement.LastOnGroundTime <= 0f) return;
        met = true;
        StartCoroutine(Meet());
    }

    private IEnumerator Meet() {
        other.Appear(hero, !movement.Body.flipX);
        float began = Time.time;
        while (Time.time - began < patience && Mathf.Abs(hero.position.x - other.transform.position.x) < apart) yield return null;
        MusicDirector.Fight("");
        other.Look();
        yield return new WaitForSeconds(0.5f);
        // Somebody knocks at the ice from below.
        for (int i = 0; i < 2; i++) {
            other.Show("knock", 0.4f);
            SoundManager.Play(SoundId.HitDealt);
            if (CameraShakeManager.Instance != null) CameraShakeManager.Instance.Shake(0.15f, 1.2f, 2f);
            IceBits.At(new Vector2(other.transform.position.x, Lake.Here.Level(!other.Below)), 7, 0.6f, 7f);
            yield return new WaitForSeconds(0.55f);
        }
        fight.Begin();
        // The fight can begin on either side.
        PixelFrame.HoldStill(new Vector2(fight.transform.position.x, Lake.Here.Level(Lake.Below) + up));
    }
}
