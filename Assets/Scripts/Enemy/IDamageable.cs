using UnityEngine;

// The only thing an attack needs to know about its target. Player, enemy and breakable
// wall all answer the same call, so no attacker ever asks what it just hit.
public interface IDamageable {
    bool TakeDamage(int damage, Vector2 attackerPos);

    // Fire, light and the end of a dash: small damage that comes along with a real blow. It must
    // not buy the target the safe moment a blow gives, or the next swing lands on nothing.
    bool TakeBurn(int damage, Vector2 attackerPos) => TakeDamage(damage, attackerPos);
}