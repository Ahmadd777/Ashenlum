using System.Globalization;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEngine;

// Our own game seen and heard the way a player gets it: a picture every so often, and the sound of every
// frame, laid out by Tools/watch/sheet.py exactly like the videos we study. Use it while the game plays.
public static class Watcher {
    public static bool Running { get; private set; }

    private static string folder;
    private static float every, next;
    private static double begin, last, length;
    private static int pictures;
    private static StringBuilder sound;
    private static readonly float[] wave = new float[1024], notes = new float[1024];

    public static void Watch(string name, float seconds, float gap = 1.2f) {
        folder = "Temp/watch/" + name;
        if (Directory.Exists(folder)) foreach (string old in Directory.GetFiles(folder)) File.Delete(old);
        Directory.CreateDirectory(folder);
        every = gap; next = 0f; pictures = 0; length = seconds;
        begin = EditorApplication.timeSinceStartup;
        last = -1;
        sound = new StringBuilder();
        EditorApplication.update -= Tick;
        EditorApplication.update += Tick;
        Running = true;
    }

    private static void Tick() {
        double t = EditorApplication.timeSinceStartup - begin;
        if (!EditorApplication.isPlaying || t > length) {
            EditorApplication.update -= Tick;
            File.WriteAllText(folder + "/sound.csv", sound.ToString());
            Running = false;
            Debug.Log($"[WATCH] {folder} pictures={pictures}");
            return;
        }
        if (t - last < 0.03) return;
        last = t;

        AudioListener.GetOutputData(wave, 0);
        AudioListener.GetSpectrumData(notes, 0, FFTWindow.Hanning);
        float sum = 0f;
        foreach (float x in wave) sum += x * x;
        sound.Append(t.ToString("0.000", CultureInfo.InvariantCulture)).Append(',').Append(Mathf.Sqrt(sum / wave.Length).ToString("0.00000", CultureInfo.InvariantCulture));
        for (int i = 0; i < 48; i++) sound.Append(',').Append(notes[Mathf.Min(1023, (int)Mathf.Pow(1023f, i / 47f))].ToString("0.000000", CultureInfo.InvariantCulture));
        sound.Append('\n');

        if (t < next) return;
        ScreenCapture.CaptureScreenshot($"{folder}/{pictures:000}_{t.ToString("0.0", CultureInfo.InvariantCulture)}.png");
        pictures++;
        next += every;
    }
}
