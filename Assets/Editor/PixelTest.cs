using System.Collections;
using System.IO;
using UnityEditor;
using UnityEditor.Media;
using UnityEngine;

// Plays the pixel room by itself and films it: over the ledge and the step, one fight, to the hearth.
// In play mode: PixelTest.Film(seconds). Ends "[PIXELTEST] ..." and Temp/pixel/unity.mp4, with every fourth picture in Temp/pixel/unity.
public static class PixelTest {
    private const int Rate = 30, Wide = 1280, Tall = 720;

    public static void Film(float seconds) => GameManager.Instance.StartCoroutine(Run(seconds, false));
    // Every other move he has, one after the other, whole and near death: 12 seconds.
    public static void Moves() => GameManager.Instance.StartCoroutine(Run(12f, true));

    private static IEnumerator Run(float seconds, bool moves) {
        GameObject hero = GameObject.Find("Player");
        var body = hero.GetComponent<SpriteRenderer>();
        var health = hero.GetComponent<PlayerHealth>();
        var feet = hero.GetComponent<PlayerState>();
        var foe = Object.FindFirstObjectByType<EnemyHealth>();
        var mind = foe.GetComponent<EnemyState>();
        float hopped = 0f, struck = 0f, began = Time.time;
        // Holds the key for a moment, as a hand does; a tap would cut the jump short.
        PlayerInput.Autoplay = () => {
            var k = new PlayerInput.Scripted();
            if (hero == null) return k;
            float x = hero.transform.position.x, t = Time.time;
            if (moves) {
                t -= began;
                bool In(float a, float b) => t > a && t < b;
                k.move = In(0.6f, 1f) ? Vector2.up : In(1.6f, 2.1f) ? Vector2.down : In(2.4f, 2.9f) || In(5.9f, 7.3f) ? Vector2.right : In(3f, 5f) ? Vector2.left : Vector2.zero;
                k.attack = In(0.7f, 0.8f) || In(1.75f, 1.85f) || In(6.4f, 6.5f);
                k.jump = In(1.4f, 1.8f) || In(3.7f, 4.1f) || In(7.9f, 8.3f);
                k.dash = In(2.5f, 2.6f) || In(6.9f, 7f);
                return k;
            }
            if (t < 1.2f) return k;
            bool alive = foe != null && foe.gameObject.activeInHierarchy && !mind.IsDead;
            if (x < 42f) {
                k.move = Vector2.right;
                if (feet.IsGrounded && t > hopped + 0.1f && (x > 15.5f && x < 17f || x > 26.5f && x < 29.2f)) hopped = t + 0.35f;
            }
            else if (alive) {
                float d = foe.transform.position.x - x, a = Mathf.Abs(d);
                bool swings = mind.IsAttacking;
                if (swings && a < 6.4f && health.CurrentHP > 0) k.move = new Vector2(-Mathf.Sign(d), 0f);
                else if (a > 3.3f && !swings) k.move = new Vector2(Mathf.Sign(d), 0f);
                else if (!swings && t > struck) {
                    k.attack = true;
                    struck = t + 0.34f;
                }
            }
            else if (x < 61f) k.move = Vector2.right;
            k.jump = t < hopped;
            return k;
        };
        Time.captureFramerate = Rate;
        string path = Path.GetFullPath("Temp/pixel/unity.mp4"), log = "", last = "";
        // A few pictures as well, to look at one by one.
        string stills = Path.GetFullPath("Temp/pixel/unity");
        Directory.CreateDirectory(stills);
        var small = new RenderTexture(Wide, Tall, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.Linear) { filterMode = FilterMode.Point };
        var frame = new Texture2D(Wide, Tall, TextureFormat.RGBA32, false);
        var film = new VideoTrackAttributes { frameRate = new MediaRational(Rate), width = Wide, height = Tall, includeAlpha = false, bitRateMode = VideoBitrateMode.High };
        using (var encoder = new MediaEncoder(path, film)) {
            for (int i = 0; i < seconds * Rate; i++) {
                yield return new WaitForEndOfFrame();
                // His death brings a new scene.
                if (body == null) break;
                if (moves && i == (int)(5.2f * Rate)) health.TakeDamage(health.CurrentHP - 20, hero.transform.position + Vector3.right);
                if (moves && i == (int)(8.15f * Rate)) health.TakeDamage(999, hero.transform.position + Vector3.right);
                Texture2D shot = ScreenCapture.CaptureScreenshotAsTexture();
                shot.filterMode = FilterMode.Point;
                Graphics.Blit(shot, small);
                RenderTexture.active = small;
                frame.ReadPixels(new Rect(0, 0, Wide, Tall), 0, 0);
                frame.Apply();
                RenderTexture.active = null;
                Object.Destroy(shot);
                encoder.AddFrame(frame);
                if (i % 4 == 0) File.WriteAllBytes($"{stills}/{i:D4}.png", frame.EncodeToPNG());
                string now = body.sprite.name;
                now = now.Substring(0, now.IndexOf('_')) + " hp" + health.CurrentHP + (foe == null || mind.IsDead ? " foe dead" : mind.IsAttacking ? " foe strikes" : "");
                if (now != last) log += $"{i / (float)Rate:F2} x{hero.transform.position.x:F1} {last = now} | ";
            }
        }
        Time.captureFramerate = 0;
        PlayerInput.Autoplay = null;
        Object.Destroy(small);
        Object.Destroy(frame);
        Debug.Log("[PIXELTEST] " + log);
    }
}
