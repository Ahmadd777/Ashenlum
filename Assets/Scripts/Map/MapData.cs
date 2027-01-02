using System;
using System.Collections.Generic;
using UnityEngine;

// The shape of every area, baked from the scenes by Ashenlum > Bake the map. The map screen draws
// from this and the save, so it can show an area without loading it.
public class MapData : ScriptableObject {
    public const string ResourceName = "MapData";

    public enum MarkKind { Rest, Door, Shop, Lamp }

    [Serializable]
    public class Room {
        public string id;
        public Rect area;
    }

    [Serializable]
    public class Mark {
        public MarkKind kind;
        public Vector2 at;
        // What the save calls a lamp, which changes once it is lit. For a door, the scene behind it.
        public string id;
        // Not drawn until this has happened. Empty: always.
        public string once;
        // A way out he has to find himself: only where he has been, and no chart tells.
        public bool secret;
    }

    [Serializable]
    public class Area {
        public string scene;
        public string title;
        public RectInt bounds;
        // One byte per tile, row by row from the bottom: 0 is rock, anything else is the room's number plus one.
        public byte[] cells;
        public List<Room> rooms = new();
        public List<Mark> marks = new();

        public bool IsWide(int room) => room >= 0 && rooms[room].area.width * rooms[room].area.height > Wide;

        public int RoomAt(Vector2 p) {
            int x = Mathf.FloorToInt(p.x) - bounds.x, y = Mathf.FloorToInt(p.y) - bounds.y;
            if (x < 0 || y < 0 || x >= bounds.width || y >= bounds.height) return -1;
            return cells[y * bounds.width + x] - 1;
        }
    }

    public TMPro.TMP_FontAsset font;
    public List<Area> areas = new();

    // Rooms are told apart by where they stand as well as by name, because most are still called "RoomBounds (n)".
    public static string RoomId(string scene, Transform room) =>
        $"{scene}/{room.name}@{Mathf.RoundToInt(room.position.x)},{Mathf.RoundToInt(room.position.y)}";

    // Rooms bigger than this are told apart by pieces.
    private const float Wide = 2600f;
    private const float PieceWide = 10f, PieceHigh = 8f;
    // The pieces he sees from where he stands: less than the screen, so that a corner is not known before he was near it.
    public static readonly Vector2[] Sight = {
        new(-10f, -8f), new(0f, -8f), new(10f, -8f), new(-10f, 0f), new(0f, 0f), new(10f, 0f), new(-10f, 8f), new(0f, 8f), new(10f, 8f),
    };

    public static string PieceId(string scene, Vector2 at) => $"{scene}#{Mathf.FloorToInt(at.x / PieceWide)},{Mathf.FloorToInt(at.y / PieceHigh)}";

    private static MapData loaded;
    public static MapData Loaded => loaded != null ? loaded : loaded = Resources.Load<MapData>(ResourceName);

    public static string TitleOf(string scene) {
        Area area = Loaded != null ? Loaded.Find(scene) : null;
        return area != null ? area.title : scene;
    }

    public Area Find(string scene) => areas.Find(a => a.scene == scene);
}
