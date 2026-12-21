# Ashenlum — AI art and audio pipeline

Decision (2026-12-21): art, animation, sound effects and music are generated with AI tools,
then cleaned up and checked by Ahmad. The Steam page will say so. Quality is the bar:
nothing ships that we would not ship if a person had drawn it.

## 1. The rule that makes or breaks AI art: consistency

One good image is easy. Two hundred images that look like the same world is the hard part,
and animation frames that stay the same character is harder still. Everything below exists
to protect consistency.

1. **One style bible** (section 3). Every prompt starts from it.
2. **A style model trained on our own art.** Collect 20–30 of the best existing sprites and
   backgrounds, train a custom model on them, generate everything from that model.
3. **Animate with bones, not frame by frame.** Generate each character as separate parts
   (head, body, arms, legs, cloak) on a transparent background, then rig and animate them in
   Unity's 2D Animation package. The parts never change, so the character never drifts.
   Use generated sprite sheets only for small effects and simple enemies.
4. **Every asset is reviewed in the game at 1080p**, next to its neighbours, before it is kept.

## 2. Tools

Check each tool's current terms on the day you pay. Commercial rights usually need a paid plan.

| Job | Tool | Why | Watch out |
| --- | --- | --- | --- |
| Sprites, icons, simple sprite sheets inside Unity | Unity AI Sprite Generator (Unity 6, AI menu) | Works in the editor; can turn one sprite into a 4×4 animation sheet | Uses Unity AI points; assets are tagged as AI-generated |
| Consistent characters, enemies, backgrounds | Scenario (custom model trained on our art) | Training on our own art keeps the style | Commercial use needs a paid plan |
| Sound effects | Unity AI Sound Generator, ElevenLabs sound effects | Fast variations of hits, steps, UI clicks | Normalise volume in the AudioMixer |
| Music | ElevenLabs Music or Suno (paid plan) | Region themes, boss themes, rest-point loop | Read the music licence for games before paying; keep the download receipt |
| Cleanup | Krita or Aseprite (free / cheap) | Fix hands, edges, transparency, palette | Do not skip this step |

Links: https://docs.unity3d.com/Packages/com.unity.ai.generators@1.6/manual/index.html ·
https://www.scenario.com · https://elevenlabs.io · https://suno.com

## 3. Style bible (draft — approve and lock before mass production)

- **World:** ash and embers. Dark, desaturated backgrounds; light is the only strong colour.
- **Player:** small, dark body, glowing core. Core colour follows stability:
  warm white above 66%, amber above 33%, flickering red below.
- **Enemies:** darker than the player, readable silhouette, one glowing weak point.
- **Regions:** each has one light colour — Ashfall grey-white, Verdant Hollow green-gold,
  Witch's Mire sickly violet, Cinder Works orange, Dim Archive cold blue, Shattered Spires
  pale cyan, Mirror Lake silver, Throne of Light gold.
- **Lines and shapes:** hand-drawn look, soft edges, no hard black outlines, no pixel art.
- **Parallax:** at least 3 layers per room — far (blurred, low contrast), mid, near (dark foreground).
- **Readability:** anything that hurts the player is brighter or redder than the background.
- **Size:** player ≈ 1.5 tiles tall; draw at 2× the final pixel size, then downscale.

## 4. Prompt templates

Fill the brackets. Keep the fixed parts word for word so every asset matches.

**Character part (for rigging):**
`[part, e.g. left arm] of [character], 2D hand-drawn game art, side view, isolated on a
transparent background, dark ash-coloured body with a soft [region colour] glow, soft edges,
no outline, no background, no text`

**Enemy (static, for rigging or a short sheet):**
`[enemy description], 2D side-view game enemy, hand-drawn, dark silhouette with one glowing
[colour] weak point, readable shape, transparent background, no text`

**Background layer:**
`[far | mid | near] parallax layer of [place], 2D side-scrolling game background, ash and
embers, desaturated, [region colour] light from [direction], wide 16:9, no characters, no text`

**Tile / platform:**
`seamless [material] platform tile for a 2D side-scroller, hand-drawn, ash-covered top edge,
[region colour] rim light, transparent background`

**Icon (talisman, ability, item):**
`game icon of [object], glowing [colour] light, dark background circle, hand-drawn, centred,
readable at 64 pixels`

**Music:**
`instrumental, [mood: lonely / tense / triumphant], [instruments: piano, strings, choir],
slow, loopable, for a dark 2D metroidvania region called [name], no vocals`

## 5. Asset log

Every generated asset gets one line in `Docs/ASSET_LOG.md`: file, tool, plan, date, prompt
(or prompt id). It is our proof of licence and the source for the Steam disclosure.

## 6. Steam disclosure (draft)

"Ashenlum's art, animation, sound effects and music were created with the help of generative
AI tools, then edited, assembled and reviewed by the developers. All gameplay, level design
and code were designed by the developers. The game does not generate content while you play."
