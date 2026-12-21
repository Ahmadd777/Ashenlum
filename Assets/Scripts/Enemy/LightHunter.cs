using UnityEngine;
using UnityEngine.Rendering.Universal;
using UnityEngine.SceneManagement;

// The King's Hunter (KingWatch sends it). A slow light that drifts after the player through
// walls and between rooms. It cannot be hurt: you outrun it, rest, or take the hit.
//
// Built from code (a bright core and a halo), so it needs no prefab; real art replaces it later.
// Lives in DontDestroyOnLoad and re-enters each new room from off screen.
public class LightHunter : MonoBehaviour {
    // Slower than a run (15), faster than a careless walk: standing still is the mistake.
    private const float Speed = 6.5f;
    private const float TouchRadius = 0.9f;
    private const int TouchDamage = 15;
    // After a hit it backs off for a moment, so one touch is one hit, not a death.
    private const float Recover = 3f;
    // A new room gives a head start before the Hunter finds the way in.
    private const float RoomDelay = 2.5f;
    private const float EnterDistance = 14f;

    private static readonly Color Tint = new Color(1f, 0.85f, 0.5f);

    private Transform target;
    private string scene;
    private float waitUntil;
    private SpriteRenderer core;
    private Light2D halo;
    private float age;

    public static LightHunter Create() {
        var go = new GameObject("Light Hunter");
        DontDestroyOnLoad(go);
        LightHunter hunter = go.AddComponent<LightHunter>();
        hunter.Build();
        go.SetActive(false);
        return hunter;
    }

    private void Build() {
        core = gameObject.AddComponent<SpriteRenderer>();
        core.sprite = Sprite.Create(Texture2D.whiteTexture, new Rect(0, 0, 4, 4), new Vector2(0.5f, 0.5f), 6f);
        core.color = Tint;
        core.sortingOrder = 60;
        transform.localScale = Vector3.one;

        halo = gameObject.AddComponent<Light2D>();
        halo.lightType = Light2D.LightType.Point;
        halo.color = Tint;
        halo.pointLightInnerRadius = 0.3f;
        halo.pointLightOuterRadius = 5f;
        halo.intensity = 2.5f;
    }

    public void Begin(Transform player) {
        gameObject.SetActive(true);
        target = player;
        EnterRoom();
    }

    public void End() {
        target = null;
        gameObject.SetActive(false);
    }

    // Off screen, behind the player, so it is felt before it is seen.
    private void EnterRoom() {
        scene = SceneManager.GetActiveScene().name;
        waitUntil = Time.time + RoomDelay;

        if (target == null) return;
        float behind = target.position.x >= 0f ? -1f : 1f;
        PlayerState state = target.GetComponentInParent<PlayerState>();
        if (state != null) behind = state.IsFacingRight ? -1f : 1f;
        transform.position = target.position + new Vector3(behind * EnterDistance, 4f, 0f);
    }

    private void Update() {
        if (GameManager.Instance != null && GameManager.Instance.IsLoading) return;

        // The player object is rebuilt with each room, so find it again.
        if (target == null) {
            PlayerMovement player = FindFirstObjectByType<PlayerMovement>();
            if (player == null) return;
            target = player.transform;
        }

        if (scene != SceneManager.GetActiveScene().name) EnterRoom();

        age += Time.deltaTime;
        float pulse = 0.8f + 0.2f * Mathf.Sin(age * 5f);
        halo.intensity = 2.5f * pulse;
        transform.Rotate(0f, 0f, 90f * Time.deltaTime);

        bool waiting = Time.time < waitUntil;
        core.enabled = !waiting;
        halo.enabled = !waiting;
        if (waiting) return;

        Vector3 to = target.position - transform.position;
        transform.position += Vector3.ClampMagnitude(to, Speed * Time.deltaTime);

        if (to.magnitude <= TouchRadius) {
            PlayerHealth health = target.GetComponentInParent<PlayerHealth>();
            if (health != null) health.TakeDamage(TouchDamage, transform.position);
            waitUntil = Time.time + Recover;
            transform.position = target.position - to.normalized * 9f + Vector3.up * 3f;
        }
    }
}
