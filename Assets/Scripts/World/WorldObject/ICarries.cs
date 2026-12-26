using UnityEngine;

// Ground that moves and takes whoever stands on it along: slabs, the baskets of a lift.
public interface ICarries {
    // What it does during the coming physics step.
    Vector2 Velocity { get; }
    // Whether he flies on when it stops. Everything else keeps hold of him.
    bool Throws => false;
}
