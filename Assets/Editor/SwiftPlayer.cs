using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

// The test player who beat the Swift, the balls and the road (28 December). He looks ahead: every step he tries out a few ways to move and takes the best.
// He sees faster than a person, so a win here says "possible", never "easy enough".
public static class SwiftPlayer {
    private static PlayerMovement mv;
    private static float began, press, gap, high, left;
    private static int falls, had, next;
    private static bool done, second;
    private static string last = "", log;

    public static IEnumerator Play(string what, float most, string file) {
        mv = UnityEngine.Object.FindFirstObjectByType<PlayerMovement>();
        log = file;
        if (mv == null || SwiftRoad.Here == null) { Say("not at the Swift's"); yield break; }
        press = blow = held = dashed = jumped = high = left = 0f;
        gap = 0.4f;
        next = 0;
        done = second = false;
        falls = had = SwiftRoad.Here.Falls;
        began = tryAt = Time.time;
        it = UnityEngine.Object.FindFirstObjectByType<Swift>();
        tower = what == "tower";
        holds = Holds;
        slabs = Slabs;
        climbed = 60f;
        ridden = 124f;
        Hang(60f, 88f);
        if (tower) Stage(0);
        Func<PlayerInput.Scripted> before = PlayerInput.Autoplay;
        PlayerInput.Autoplay = what == "tower" ? Tower : what == "road" ? Climb : what == "balls" ? Bounce : what == "wind" ? Ride : Fight;
        while (!done && Time.time - began < most && mv != null && SwiftRoad.Here != null) yield return null;
        PlayerInput.Autoplay = before;
        if (!done) Say($"NOT DONE ({what}) after {most:0} s, {falls - had} falls, {last}");
    }

    // THE TOWER: the three ways one after the other, with what has broken behind him. Whoever falls begins at the first again.
    private static bool tower;
    private static int stage;
    private static float climbed, bounced, below, ridden;
    private static float[][] holds, slabs;

    private static void Hang(float lo, float hi) {
        below = lo;
        bounced = hi;
        balls.Clear();
        foreach (SwiftThorn t in UnityEngine.Object.FindObjectsByType<SwiftThorn>(FindObjectsSortMode.None)) if (t.GetComponent<PogoTarget>() != null && t.transform.position.y > lo && t.transform.position.y < hi) balls.Add(t);
        balls.Sort((p, q) => p.transform.position.y.CompareTo(q.transform.position.y));
    }

    private static void Stage(int i) {
        stage = i;
        next = 0;
        second = false;
        press = blow = 0f;
        gap = 0.2f;
        if (i == 0) { holds = new[] { new[] { 1f, 129f, 133f }, new[] { -1f, 134.5f, 138f }, new[] { 0f, 29f, 34f, 141.5f } }; climbed = 141.5f; }
        if (i == 1) Hang(141.5f, 157.2f);
        if (i == 2) { slabs = new[] { new[] { 0f, 24.2f, 26.8f, 162.2f }, new[] { 0f, 29.4f, 31.8f, 167.2f }, new[] { 0f, 22.8f, 27f, 172f } }; ridden = 172f; }
    }

    private static PlayerInput.Scripted Tower() {
        if (stage > 0 && mv != null && mv.LastOnGroundTime > 0f && mv.rb.position.y < 126f) Stage(0);
        return stage == 0 ? Climb() : stage == 1 ? Bounce() : Ride();
    }

    private static void Up(string what) {
        Say($"{what} in {Time.time - began:0.0} s, {falls - had} falls");
        if (tower && stage < 2) Stage(stage + 1); else done = true;
    }

    private static void Say(string what) => File.AppendAllText(log, what + "\n");
    private static bool Fell() {
        if (SwiftRoad.Here.Falls == falls) return false;
        falls = SwiftRoad.Here.Falls;
        Say($"fall {falls - had}: {last}, highest {high:0.0}");
        press = held = blow = high = 0f;
        gap = 0.35f;
        next = 0;
        second = false;
        if (tower) Stage(0);
        return true;
    }

    // THE ROAD: side, low, high of each bright patch; side 0 is a ledge: left, right, height.
    private static readonly float[][] Holds = { new[] { 1f, 9f, 14f }, new[] { -1f, 14f, 18.5f }, new[] { 1f, 19.5f, 23.5f }, new[] { -1f, 25f, 29f }, new[] { 0f, 24f, 30f, 32f }, new[] { 1f, 37f, 41f }, new[] { -1f, 42.5f, 46f }, new[] { 1f, 48f, 51f }, new[] { -1f, 53.5f, 56.5f }, new[] { 0f, 29f, 34f, 60f } };

    private static float Way(float[] p, float x) {
        float to = p[0] == 0f ? (p[1] + p[2]) * 0.5f : p[0] > 0f ? 35f : 21f;
        return Mathf.Abs(to - x) < 0.3f ? 0f : Mathf.Sign(to - x);
    }

    // How far from the middle of the patch he comes down, if he turns after a while and jumps again after a while.
    private static float Miss(float[] p, Vector2 me, Vector2 v, float turn, float two) {
        bool used = two < 0f;
        for (float t = 0f; t < 1.6f; t += 0.02f) {
            if (!used && t >= two) { used = true; v.y = v.y * 0.2f + 25.8f; }
            float g = v.y > 0f ? 50f : 67f, was = me.y;
            if (Mathf.Abs(v.y) < 4f) g *= 0.6f;
            v.x = Mathf.MoveTowards(v.x, (t < turn ? 0f : Way(p, me.x)) * 14f, 1.9f);
            v.y = Mathf.Max(-20f, v.y - (g + 1.1f * v.y) * 0.02f);
            me += v * 0.02f;
            if (p[0] == 0f) {
                float top = p[3] + 0.83f;
                if (was >= top && me.y < top && v.y < 0f) return me.x > p[1] + 0.2f && me.x < p[2] - 0.2f ? Mathf.Abs(me.x - (p[1] + p[2]) * 0.5f) * 0.1f : 20f;
            } else if (p[0] > 0f ? me.x > 33f : me.x < 23f) {
                float lo = p[1] + 0.8f, hi = p[2] - 0.75f;
                return me.y < lo ? 5f + lo - me.y : me.y > hi ? 5f + me.y - hi : Mathf.Abs(me.y - Mathf.Lerp(lo, hi, 0.45f));
            }
            if (me.x > 33f || me.x < 23f) { me.x = Mathf.Clamp(me.x, 23f, 33f); if (t > 0.12f) return 15f; }
        }
        return 30f;
    }

    private static PlayerInput.Scripted Climb() {
        var o = new PlayerInput.Scripted();
        if (done || mv == null || SwiftRoad.Here == null) return o;
        Vector2 me = mv.rb.position, v = mv.rb.linearVelocity;
        press -= Time.deltaTime;
        gap -= Time.deltaTime;
        Fell();
        high = Mathf.Max(high, me.y);
        bool ground = mv.LastOnGroundTime > 0f && Mathf.Abs(v.y) < 1f, right = me.x > 33.4f, wall = !ground && (right || me.x < 22.6f);
        if (ground && me.y > climbed) { Up("UP THE ROAD"); return o; }
        if (ground) { next = !tower && me.y > 31.5f ? 5 : 0; second = false; }
        // From the back of the ledge he comes to the wall too low: a run-up first.
        if (tower && ground && me.x < 26.2f) { o.move.x = 1f; return o; }
        // On a new patch: let go of the button first, or the next jump is never pressed.
        if (wall) for (int i = next; i < holds.Length; i++) if (holds[i][0] == (right ? 1f : -1f) && me.y > holds[i][1] - 0.2f && me.y < holds[i][2] + 0.6f) { next = i + 1; second = false; press = 0f; gap = 0.04f; break; }
        float[] p = holds[Mathf.Min(next, holds.Length - 1)], here = wall && next > 0 ? holds[next - 1] : null;
        last = $"going for {next}";
        o.move.x = wall ? (right ? 1f : -1f) : Way(p, me.x);
        if (gap <= 0f && ground) { press = 0.42f; gap = 0.5f; left = Time.time; }
        else if (wall && here != null && here[0] != 0f && Time.time - left > 0.1f && me.y < here[2] - 1.3f) {
            if (press > 0f) press = 0f;
            else if (gap <= 0f) { press = 0.42f; gap = 0.2f; left = Time.time; }
        } else if (!ground && !wall && Time.time - left > 0.08f) {
            float best = 99f, turn = 0f, two = -1f;
            for (float a = 0f; a < 0.45f; a += 0.1f) {
                float m = Miss(p, me, v, a, -1f);
                if (m < best - 0.05f) { best = m; turn = a; two = -1f; }
                for (float s = 0f; !second && s < 0.75f; s += 0.04f) { m = Miss(p, me, v, a, s) + 0.1f; if (m < best - 0.05f) { best = m; turn = a; two = s; } }
            }
            if (turn > 0.01f) o.move.x = 0f;
            if (two >= 0f && two < 0.02f) { if (press > 0f) press = 0f; else { press = 0.42f; second = true; } }
        }
        o.jump = press > 0f;
        return o;
    }

    // THE BALLS: up beside the next one, over it, down held BEFORE the blow, and the blow carries him.
    private static readonly List<SwiftThorn> balls = new();

    private static PlayerInput.Scripted Bounce() {
        var o = new PlayerInput.Scripted();
        if (done || mv == null || SwiftRoad.Here == null) return o;
        Vector2 me = mv.rb.position;
        float vy = mv.rb.linearVelocity.y;
        bool ground = mv.LastOnGroundTime > 0f && vy < 1f;
        press -= Time.deltaTime;
        gap -= Time.deltaTime;
        blow -= Time.deltaTime;
        Fell();
        high = Mathf.Max(high, me.y);
        if (ground && me.y > bounced - 1f) { Up("UP THE BALLS"); return o; }
        if (ground && me.y < below + 2f) next = 0;
        last = $"at ball {next}";
        bool end = next >= balls.Count;
        Vector2 b = end ? new Vector2(31.5f, bounced + 0.8f) : (Vector2)balls[next].transform.position;
        float over = me.y - b.y, side = me.x >= b.x ? 1f : -1f, apex = me.y + (vy > 0f ? vy * vy / 110f : 0f);
        if (b.x + side * 1.6f > 32.6f || b.x + side * 1.6f < 23.4f) side = -side;
        float aim = end ? (me.y < bounced + 0.9f ? 27.6f : b.x) : over < 1.45f && !(vy < 0f && over > 1.2f) ? b.x + side * (ground ? 2.2f : 1.6f) : b.x;
        o.move.x = Mathf.Abs(aim - me.x) < 0.2f ? 0f : Mathf.Sign(aim - me.x);
        if (gap <= 0f && ground && Mathf.Abs(aim - me.x) < 0.5f) { press = 0.45f; gap = 0.5f; }
        if (gap <= 0f && !ground && vy < 5f && apex < b.y + (end ? 0.4f : 1.4f) && !(end && me.x > 29.5f && me.y > bounced + 0.8f)) { press = end ? 0.4f : 0.1f; gap = 0.5f; }
        o.jump = press > 0f;
        if (end || ground) return o;
        if (over > 0.8f) o.move.y = -1f;
        if (vy < 0f && over > 0.9f && over < 2.4f && Mathf.Abs(b.x - me.x) < 0.85f && blow <= 0f) blow = 0.4f;
        o.attack = blow > 0.3f;
        if (blow > 0f && vy > 10f && over > 0.5f) { next++; blow = press = 0f; gap = 0.12f; }
        return o;
    }

    // THE WIND: he stands against it on his slab, and leaps when the wind he will have on the way sets him down on the next one.
    private static readonly float[][] Slabs = { new[] { 0f, 24.2f, 26.8f, 93f }, new[] { 0f, 29.4f, 31.8f, 98.2f }, new[] { 0f, 24.2f, 26.6f, 103.4f }, new[] { 0f, 29.6f, 31.8f, 108.6f }, new[] { 0f, 24.2f, 26.4f, 113.8f }, new[] { 0f, 29.6f, 31.8f, 119f }, new[] { 0f, 22.8f, 27f, 124f } };

    private static float Lands(float[] p, Vector2 me, Vector2 v, float turn, float two) {
        float mid = (p[1] + p[2]) * 0.5f, top = p[3] + 0.83f;
        bool used = two < 0f;
        for (float t = 0f; t < 1.6f; t += 0.02f) {
            if (!used && t >= two) { used = true; v.y = v.y * 0.2f + 25.8f; }
            float g = v.y > 0f ? 50f : 67f, was = me.y, way = t < turn || Mathf.Abs(mid - me.x) < 0.3f ? 0f : Mathf.Sign(mid - me.x);
            if (Mathf.Abs(v.y) < 4f) g *= 0.6f;
            v.x = Mathf.MoveTowards(v.x, way * 13.8f + SwiftWind.Here.At(Time.time + t), 1.9f);
            v.y = Mathf.Max(-20f, v.y - (g + 1.1f * v.y) * 0.02f);
            me += v * 0.02f;
            if (me.x > 32.8f || me.x < 23.2f) return 15f;
            if (was >= top && me.y < top && v.y < 0f) return me.x > p[1] && me.x < p[2] ? Mathf.Abs(me.x - mid) : 10f + Mathf.Abs(me.x - mid);
        }
        return 30f;
    }

    private static PlayerInput.Scripted Ride() {
        var o = new PlayerInput.Scripted();
        if (done || mv == null || SwiftRoad.Here == null || SwiftWind.Here == null) return o;
        Vector2 me = mv.rb.position, v = mv.rb.linearVelocity;
        press -= Time.deltaTime;
        gap -= Time.deltaTime;
        Fell();
        high = Mathf.Max(high, me.y);
        bool ground = mv.LastOnGroundTime > 0f && Mathf.Abs(v.y) < 1f;
        if (ground && me.y > ridden) { Up("THROUGH THE WIND"); return o; }
        if (ground && Time.time - left > 0.2f) { next = Array.FindIndex(slabs, q => q[3] > me.y); second = false; }
        float[] p = slabs[Mathf.Clamp(next, 0, slabs.Length - 1)];
        last = $"slab {next}, wind {SwiftWind.Here.At(Time.time):0}";
        float best = 99f, turn = 0f, two = -1f;
        Vector2 from = ground ? new Vector2(v.x, 32f) : v;
        for (float a = 0f; a < 0.45f; a += 0.1f) {
            float m = Lands(p, me, from, a, -1f);
            if (m < best - 0.05f) { best = m; turn = a; two = -1f; }
            for (float s = ground ? 0.12f : 0f; !second && s < 0.75f; s += 0.04f) { m = Lands(p, me, from, a, s) + 0.1f; if (m < best - 0.05f) { best = m; turn = a; two = s; } }
        }
        if (ground && Time.time - left > 0.2f) {
            float stand = next == 0 ? 31f : (slabs[next - 1][1] + slabs[next - 1][2]) * 0.5f;
            o.move.x = Mathf.Abs(stand - me.x) < 0.12f ? -Mathf.Sign(SwiftWind.Here.At(Time.time)) * Mathf.Abs(SwiftWind.Here.At(Time.time)) / 13.8f : Mathf.Sign(stand - me.x);
            if (gap <= 0f && press <= 0f && best < 0.7f) { press = 0.42f; gap = 0.2f; left = Time.time; }
        } else {
            float mid = (p[1] + p[2]) * 0.5f;
            o.move.x = turn > 0.01f || Mathf.Abs(mid - me.x) < 0.3f ? 0f : Mathf.Sign(mid - me.x);
            if (!ground && Time.time - left > 0.1f && two >= 0f && two < 0.02f) { if (press > 0f) press = 0f; else { press = 0.42f; second = true; } }
        }
        o.jump = press > 0f;
        return o;
    }

    // THE SWIFT: in the gap when there is one (Safe). Otherwise out of the line with the least trouble: a step, a dash, a jump, and only then the second jump.
    private static Swift it;
    private static float held, blow, jumped, dashed, tryAt;

    private static Vector2 Ahead(Vector2 at, Vector2 v, int way, float walk, float time, bool dash) {
        for (float t = 0f; t < time; t += 0.02f) {
            if (dash && t < 0.12f) v = new Vector2(way * 30f, 0f);
            else v = new Vector2(Mathf.MoveTowards(v.x, t < walk ? way * 16f : 0f, 2.6f), Mathf.Max(-20f, v.y - ((v.y > 0f ? 50f : 67f) + 1.1f * v.y) * 0.02f));
            at += v * 0.02f;
            at.x = Mathf.Clamp(at.x, it.LeftEnd + 0.4f, it.RightEnd - 0.4f);
            if (at.y < it.Ground + 0.83f) { at.y = it.Ground + 0.83f; v.y = 0f; }
        }
        return at;
    }

    private static PlayerInput.Scripted Fight() {
        var o = new PlayerInput.Scripted();
        if (done || mv == null || it == null || SwiftRoad.Here == null) return o;
        Vector2 me = mv.rb.position, v = mv.rb.linearVelocity;
        float now = Time.time;
        held -= Time.deltaTime;
        blow -= Time.deltaTime;
        if (it.Health.IsDead) { done = true; Say($"THE SWIFT LANDS in try {falls - had + 1} after {now - tryAt:0.0} s, second {now - began:0.0}"); return o; }
        if (Fell()) tryAt = now;
        if (!it.Fighting) { o.move.x = 1f; tryAt = now; return o; }
        high = Mathf.Max(high, me.y);
        last = $"{now - tryAt:0} s, it {it.Health.CurrentHP}, part {it.Phase}, {it.Doing}";
        bool ground = mv.LastOnGroundTime > 0f && v.y < 1f;
        if (ground) second = false;
        if (!float.IsNaN(it.Safe)) { float d = it.Safe - me.x; o.move.x = Mathf.Abs(d) < 0.15f + Mathf.Abs(v.x) * 0.035f ? 0f : Mathf.Sign(d); return o; }
        SwiftLine[] all = UnityEngine.Object.FindObjectsByType<SwiftLine>(FindObjectsSortMode.None);
        float x = it.transform.position.x, near = Mathf.Abs(x - me.x), top = -99f, still = 9f;
        float want = Mathf.Clamp(it.Open ? x - Mathf.Sign(x - me.x) * 1.9f : Mathf.Lerp(me.x, (it.LeftEnd + it.RightEnd) * 0.5f, 0.05f), it.LeftEnd + 1f, it.RightEnd - 1f);
        int go = 0, act = 0;
        bool can = ground || !second && now - jumped > 0.12f, may = mv.DashCharges > 0 && now - dashed > 0.5f;
        for (int d = -1; d <= 1; d++) for (int k = 0; k < (d == 0 ? 1 : 12); k++) for (int h = 0; h < 3; h++) {
            if (h == 1 && !can || h == 2 && (!may || d == 0)) continue;
            float walk = d == 0 ? 0f : 0.04f + k * 0.06f, clear = 1.3f, up = 0f;
            var from = new Vector2(v.x, h != 1 ? v.y : ground ? 32f : v.y * 0.2f + 25.8f);
            foreach (SwiftLine l in all) {
                if (l.Cut || l.Age < 0.08f) continue;
                Vector2 at = Ahead(me, from, d, walk, Mathf.Max(0f, l.Due), h == 2);
                up = at.y - it.Ground - 0.83f;
                clear = Mathf.Min(clear, SwiftLine.Off(at - Vector2.up * 0.5f, l.A, l.B), SwiftLine.Off(at + Vector2.up * 0.6f, l.A, l.B), SwiftLine.Off(at, l.A, l.B));
            }
            if (d == 0 && h == 0) still = clear;
            float worth = clear * 10f - up * 0.25f - Mathf.Abs(Mathf.Clamp(me.x + d * walk * 15f, it.LeftEnd, it.RightEnd) - want) * 0.1f - (h == 0 ? 0f : h == 2 ? 2.5f : ground ? 3f : 6f);
            if (worth > top) { top = worth; go = d; act = h; }
        }
        o.move.x = go;
        o.jump = held > 0f;
        if (act == 1) {
            if (!ground) second = true;
            if (held > 0f) { o.jump = false; held = 0f; } else { held = 0.36f; o.jump = true; jumped = now; }
        }
        if (act == 2) { o.dash = true; o.jump = false; held = 0f; dashed = now; }
        if (it.Open && near < 2.7f && Mathf.Abs(it.transform.position.y - me.y) < 2.4f && still > 0.95f) { o.move.x = Mathf.Sign(x - me.x) * 0.2f; if (blow <= 0f) blow = 0.36f; }
        o.attack = blow > 0.28f;
        return o;
    }
}
