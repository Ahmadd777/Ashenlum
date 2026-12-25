using System.Collections.Generic;
using UnityEngine;

// His body is his life bar: whole he is coal with one spark in it, then he cracks, and near death he is a fire that still
// wears a few black plates. The animator only knows the whole one; the same pose of the other two is put in its place here.
// The drawings come from Tools/art/practice/hero_move.py.
public class HeroBody : MonoBehaviour {
    private readonly Dictionary<Sprite, Sprite[]> poses = new();
    private SpriteRenderer body;
    private PlayerHealth health;

    public static void Attach(SpriteRenderer body, PlayerState state) {
        var hero = body.gameObject.AddComponent<HeroBody>();
        hero.body = body;
        hero.health = state.GetComponent<PlayerHealth>();
        var named = new Dictionary<string, Sprite[]>();
        for (int i = 0; i < 3; i++) {
            foreach (Sprite s in Resources.LoadAll<Sprite>("Player/Body" + (i + 1))) {
                if (!named.TryGetValue(s.name, out Sprite[] three)) named[s.name] = three = new Sprite[3];
                three[i] = s;
                hero.poses[s] = three;
            }
        }
    }

    // After the animator, which writes the whole one again every frame.
    private void LateUpdate() {
        if (body.sprite == null || !poses.TryGetValue(body.sprite, out Sprite[] three)) return;
        Sprite now = three[(int)health.CurrentStabilityState];
        if (now != null) body.sprite = now;
    }
}
