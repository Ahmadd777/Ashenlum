using UnityEngine;

// An enemy whose hide depends on where or when it is struck. It answers with the damage that gets
// through: 0 is a clang, more than was dealt is a weak moment.
public interface IArmoured {
    int Soak(int damage, Vector2 attackerPos);
}
