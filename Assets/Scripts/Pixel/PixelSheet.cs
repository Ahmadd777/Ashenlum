using System.Collections.Generic;
using UnityEngine;

// A sheet in Resources/Pixel: its moves, their pictures, and how long each picture stands (Times.txt, written by Tools/art/pixel/unity.py).
public static class PixelSheet {
    public class Move { public Sprite[] frames; public float[] times; }

    private static readonly Dictionary<string, Dictionary<string, Move>> read = new();

    public static Dictionary<string, Move> Load(string sheet) {
        // A picture that was thrown away with a scene has to be read again.
        if (read.TryGetValue(sheet, out var known) && known.Count > 0) {
            bool alive = true;
            foreach (Move m in known.Values) alive &= m.frames[0] != null;
            if (alive) return known;
        }
        var named = new Dictionary<string, Sprite>();
        foreach (Sprite s in Resources.LoadAll<Sprite>("Pixel/" + sheet)) named[s.name] = s;
        var moves = read[sheet] = new Dictionary<string, Move>();
        foreach (string line in Resources.Load<TextAsset>("Pixel/Times").text.Split('\n')) {
            string[] w = line.Trim().Split(' ');
            if (w.Length < 3 || w[0] != sheet) continue;
            var move = new Move { frames = new Sprite[w.Length - 2], times = new float[w.Length - 2] };
            for (int i = 0; i < move.frames.Length; i++) {
                move.frames[i] = named[w[1] + "_" + i];
                move.times[i] = int.Parse(w[i + 2]) / 1000f;
            }
            moves[w[1]] = move;
        }
        return moves;
    }
}
