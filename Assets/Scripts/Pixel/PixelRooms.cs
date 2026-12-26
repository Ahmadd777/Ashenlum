using System;
using UnityEngine;

// What the picture may show from where, for places that are drawn and not made of tiles. PixelFrame asks here first, and its limits
// glide from one room to the next. A cave never shows the land above it, and the sky never the edge of its own picture.
public class PixelRooms : MonoBehaviour {
    [Serializable]
    public struct Room {
        [Tooltip("Where he is")] public Rect area;
        [Tooltip("What may be seen from there")] public Rect view;
    }

    [SerializeField] private Room[] rooms;

    private static PixelRooms here;
    private int last = -1;

    private void Awake() => here = this;

    private void OnDestroy() {
        if (here == this) here = null;
    }

    // Between two rooms the last one still holds.
    public static bool At(Vector2 him, out Rect view) {
        view = default;
        if (here == null || here.rooms == null) return false;
        for (int i = 0; i < here.rooms.Length; i++)
            if (here.rooms[i].area.Contains(him)) { here.last = i; break; }
        if (here.last < 0) return false;
        view = here.rooms[here.last].view;
        return view.width > 0f;
    }
}
