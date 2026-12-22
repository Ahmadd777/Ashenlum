# Code map (generated — do not edit; run `.claude/skills/code-map/map.py`)

Grep this file for a name, then open only that file near that line.

## Assets/Scripts/Audio
- SoundId (enum) [SoundBank.cs:4]
- SoundBank : ScriptableObject [SoundBank.cs:31] — Find()
- Entry [SoundBank.cs:33] — id, clips, volume, pitchVariance, minInterval
- SoundManager : MonoBehaviour [SoundManager.cs:9] — Instance, Hook(), Play(), PlayAt(), PlayMusic(), StopMusic(), SetMasterVolume(), SetSfxVolume(), SetMusicVolume(), GetVolume()

## Assets/Scripts
- Bootstrapper [Bootstrapper.cs:4] — Execute()
- CheatMenu : MonoBehaviour [CheatMenu.cs:8] — OverviewActive
- Tab (enum) [CheatMenu.cs:32]
- GameManager : MonoBehaviour [GameManager.cs:8] — Instance, activeRun, Assets, CurrentProfileId, OnSceneReady, IsLoading, CurrentLumens, StartNewGame(), ContinueGame(), LoadProfile(), DeleteProfile(), CountKill(), MarkDirty(), SaveNow(), GoToScene(), SetCheckpoint(), GoToCheckpoint(), TravelToCheckpoint(), HasCheckpoint(), GetCheckpointEntranceId(), RegisterBrokenWall(), IsWallBroken(), RegisterEvent(), HasSeenEvent(), GrantAbility(), OnLumensChanged, AddLumens(), TakeLumens(), UseBundle(), PlayerDied(), CollectShade()
- GameRunProfile [GameRunProfile.cs:7] — currentArea, targetEntranceId, isTransitioningScenes, maxHp, currentHp, runTime, freshRun, resumeType, resumeScene, resumeId, openedCheckpoints, hasCheckpoint, checkpointScene, checkpointEntranceId, lumens, droppedLumens, dropScene, dropPosition, HasShade, bundles, BundleCount(), AddBundle(), ConsumeBundle(), shopSold, ShopSold(), RecordShopSale(), TalismanSlots, strengthLevel, AddStrength(), ownedTalismans, equippedTalismans, Owns(), AddTalisman(), IsEquipped(), Equip(), Unequip(), bonusMaxHp, bonusHealPercent, bonusDashes, ownedAbilities, equippedAbility, OwnsAbility(), AddAbility(), EquipAbility(), UnequipAbility(), isDashUnlocked, isDoubleJumpUnlocked, isWallJumpUnlocked, IsAbilityUnlocked(), SetAbilityUnlocked(), ToSave(), ApplySave(), seenEvents, defeatedBosses, brokenWalls, temporaryRemoved, permanentRemoved
- ResumeType (enum) [GameRunProfile.cs:23]

## Assets/Scripts/Camera
- BossEncounter : MonoBehaviour [BossEncounter.cs:4] — AlreadyBeaten, Begin()
- BossTrigger : MonoBehaviour [BossTrigger.cs:5]
- CameraManager : MonoBehaviour [CameraManager.cs:9] — CurrentRoom, SetRoom(), LookUp(), LookDown(), ResetLook()
- CameraRoomBounds : MonoBehaviour [CameraRoomBounds.cs:5] — TrackedYOffset, AllowLookUp, AllowLookDown, LookUpDistance, LookDownDistance, LockX, MinX, MaxX, LockY, MinY, MaxY
- CameraShake : MonoBehaviour [CameraShake.cs:5] — Shake()
- CameraSwitcher : MonoBehaviour [CameraSwitcher.cs:6] — SwitchToBossCam(), SwitchToGameplayCam(), SwitchTo()
- SecretRoom : MonoBehaviour [SecretRoom.cs:8]

## Assets/Scripts/Dialogue
- Conversation : ScriptableObject [Conversation.cs:4] — speakerName, sentences
- Dialogue : Interactable [Dialogue.cs:4]
- DialogueManager : MonoBehaviour [DialogueManager.cs:6] — Instance, IsDialogueActive, StartDialogue()

## Assets/Scripts/Enemy/BasicEnemy
- BasicEnemyAI : MonoBehaviour [BasicEnemyAI.cs:5]
- BasicEnemyAttack : MonoBehaviour, IRespawnReset [BasicEnemyAttack.cs:4] — ResetForRespawn()

## Assets/Scripts/Enemy/BossSpecials/King/Attacks
- KingArrow : KingAttack [KingArrow.cs:5] — Act()
- KingDivergingLines : KingAttack [KingDivergingLines.cs:5] — Act()
- KingLines : KingAttack [KingLines.cs:6] — Act()
- KingRadiance : KingAttack [KingRadiance.cs:5] — Scripted, CanOverlap, Act()
- KingRetribution : KingAttack [KingRetribution.cs:5] — Scripted, CanOverlap, Act()
- KingSpearLines : KingAttack [KingSpearLines.cs:5] — Act()
- KingSpike : KingAttack [KingSpike.cs:5] — Act()

## Assets/Scripts/Enemy/BossSpecials/King
- KingAnimation : MonoBehaviour [KingAnimation.cs:6]
- KingArena : MonoBehaviour [KingArena.cs:3] — Center, LeftX, RightX, FloorY, CeilY, Width, Height, ClampX(), SlotX()
- KingAttack : MonoBehaviour [KingAttack.cs:5] — Weight, Recovery, Timeout, Scripted, CanOverlap, DisplayName, CanUse(), Act()
- KingBrain : MonoBehaviour [KingBrain.cs:6] — BossId, Active, Player, CurrentMain, CurrentExtra, TransitionAttack, PunishAttack, Pool, PunishHitsNeeded, PunishProgress, GreedNow, PaceNow, TelegraphScale, LightDamage, PlayerLayer, LightSprite, TelegraphColor, ActiveColor, SortingLayer, SortingOrder, Activate(), Deactivate()
- KingCredits : MonoBehaviour [KingCredits.cs:5] — Play()
- KingEclipse : MonoBehaviour [KingEclipse.cs:6] — Current, Previewing, Preview(), StopPreview()
- Tint [KingEclipse.cs:10] — label, root, start, end, renderers, bases, Collect(), Apply()
- KingEncounter : MonoBehaviour [KingEncounter.cs:5] — AlreadyBeaten, Started, Begin()
- KingHealth : MonoBehaviour, IDamageable [KingHealth.cs:5] — CurrentHP, MaxHP, Normalized, OnHealthChanged, OnDied, OnHit, DebugSetHealth(), TakeDamage(), Burn()
- KingLight : MonoBehaviour [KingLight.cs:6] — KillAll(), FallbackSprite, Spawn()
- KingPhaseTuning [KingPacing.cs:4] — name, idleBeat, telegraphScale, recoveryScale, doubleUpChance
- KingPacing : MonoBehaviour [KingPacing.cs:15] — For()
- KingRing : MonoBehaviour [KingRing.cs:5] — Spawn()
- KingState : MonoBehaviour [KingState.cs:4] — CurrentState, IsDead, Phase, IsFacingRight, IsActing, SetFacing(), FaceTowards()
- KingStateType (enum) [KingState.cs:5]
- KingThrone : Interactable [KingThrone.cs:4]

## Assets/Scripts/Enemy/BossSpecials/SecretaryBird/Attacks
- SecretaryBirdDive : SecretaryBirdAttack [SecretaryBirdDive.cs:4] — DisplayName, Act()
- SecretaryBirdFeatherVolley : SecretaryBirdAttack [SecretaryBirdFeatherVolley.cs:4] — DisplayName, Act()
- SecretaryBirdStomp : SecretaryBirdAttack [SecretaryBirdStomp.cs:4] — DisplayName, Act()
- SecretaryBirdWallDash : SecretaryBirdAttack [SecretaryBirdWallDash.cs:4] — DisplayName, Act()

## Assets/Scripts/Enemy/BossSpecials/SecretaryBird
- SecretaryBirdAnimation : MonoBehaviour [SecretaryBirdAnimation.cs:5] — SetDashing(), SetPerched(), SetStomping(), Aim(), ClearAim()
- SecretaryBirdArena : MonoBehaviour [SecretaryBirdArena.cs:3] — Center, LeftX, RightX, FloorY, CeilY, CenterX, Width, SideOf(), FurthestWallFrom(), NearestWallFrom(), WallX(), Perch(), HeightTOf(), ClampX(), ClampY(), Clamp()
- SecretaryBirdAttack : MonoBehaviour [SecretaryBirdAttack.cs:4] — Weight, Recovery, Timeout, DisplayName, CanUse(), Act()
- SecretaryBirdAttackController : MonoBehaviour [SecretaryBirdAttackController.cs:3] — EnableDashHitbox(), DisableDashHitbox(), EnableDiveHitbox(), DisableDiveHitbox(), DisableAllHitboxes()
- SecretaryBirdBodyDamage : MonoBehaviour [SecretaryBirdBodyDamage.cs:3]
- SecretaryBirdBrain : MonoBehaviour [SecretaryBirdBrain.cs:6] — BossId, Active, CurrentAttack, Activate(), Deactivate()
- SecretaryBirdCollision : MonoBehaviour [SecretaryBirdCollision.cs:3]
- SecretaryBirdDebugHUD : MonoBehaviour [SecretaryBirdDebugHUD.cs:3]
- SecretaryBirdHealth : MonoBehaviour, IDamageable [SecretaryBirdHealth.cs:4] — CurrentHP, MaxHP, Normalized, OnHealthChanged, OnDied, TakeDamage()
- SecretaryBirdMovement : MonoBehaviour [SecretaryBirdMovement.cs:4] — IsDashing, Arena, Body, Position, DefaultGravity, ReportImpact(), Stop(), SetGravity(), ResetGravity(), ClampInsideArena(), Dash(), Glide(), Hold()
- PhaseTuning [SecretaryBirdPacing.cs:4] — name, idleBeat, telegraphScale, recoveryScale, speedScale, maxFeints, feintChance
- SecretaryBirdPacing : MonoBehaviour [SecretaryBirdPacing.cs:16] — For()
- SecretaryBirdProjectile : MonoBehaviour [SecretaryBirdProjectile.cs:4] — Launch()
- SecretaryBirdShockwave : MonoBehaviour [SecretaryBirdShockwave.cs:3] — Launch()
- SecretaryBirdState : MonoBehaviour [SecretaryBirdState.cs:3] — CurrentState, IsDead, IsFacingRight, Phase, IsActing, IsVulnerableWindow, SetFacing(), FaceTowards()
- BossStateType (enum) [SecretaryBirdState.cs:4]
- SecretaryBirdTelegraph : MonoBehaviour [SecretaryBirdTelegraph.cs:4] — Clear(), Draw(), Flash()

## Assets/Scripts/Enemy/CeilingShooter
- CeilingShooterAI : MonoBehaviour, IRespawnReset [CeilingShooterAI.cs:5] — ResetForRespawn()
- CeilingShot : MonoBehaviour, IDamageable [CeilingShot.cs:5] — Launch(), TakeDamage()

## Assets/Scripts/Enemy
- CombatZone : MonoBehaviour [CombatZone.cs:3] — pointA, pointB
- Corpse : MonoBehaviour [Corpse.cs:5] — Pop()
- EnemyAnimation : MonoBehaviour [EnemyAnimation.cs:3] — TriggerHit(), TriggerPrepare(), TriggerAttack(), SetDashing(), TriggerSlam(), TriggerCharge()
- EnemyHealth : MonoBehaviour, IDamageable [EnemyHealth.cs:6] — ResetToSpawn(), Update(), TakeDamage(), OnDied
- EnemyHitbox : MonoBehaviour [EnemyHitbox.cs:3]
- EnemyState : MonoBehaviour [EnemyState.cs:4] — CurrentState, IsFacingRight, IsKnocked, IsAttacking, IsDead
- EnemyStateType (enum) [EnemyState.cs:5]
- IDamageable (interface) [IDamageable.cs:5]
- IRespawnReset (interface) [IRespawnReset.cs:3]

## Assets/Scripts/Enemy/D
- DashBruteAI : MonoBehaviour [DashBruteAI.cs:5]
- DashBruteAttackController : MonoBehaviour, IRespawnReset [DashBruteAttackController.cs:4] — ResetForRespawn(), CanAttack(), StartDashAttack()

## Assets/Scripts/Enemy/FlyingEnemy
- FlyingEnemyAI : MonoBehaviour [FlyingEnemyAI.cs:3] — StartRecover()
- FlyingEnemyAttack : MonoBehaviour, IRespawnReset [FlyingEnemyAttack.cs:4] — ResetForRespawn()

## Assets/Scripts/Enemy/Witch
- WitchAI : MonoBehaviour, IRespawnReset [WitchAI.cs:7] — ResetForRespawn()
- WitchProjectile : MonoBehaviour [WitchProjectile.cs:6] — Launch()

## Assets/Scripts/Input
- GameInput [GameInput.cs:12] — PadA, PadB, PadX, PadY, PadLB, PadRB, PadView, PadMenu, UsingGamepad, CancelPressed, PausePressed, InventoryPressed(), ConfirmPadPressed, Move(), LookUpHeld, LookDownHeld
- GamepadSupport : MonoBehaviour [GamepadSupport.cs:10]
- RunTimerUI : MonoBehaviour [RunTimerUI.cs:8] — Format()

## Assets/Scripts/Inventory
- AbilityType (enum) [AbilityType.cs:2]
- ActiveAbility : ScriptableObject [ActiveAbility.cs:4] — id, Id, abilityName, description, icon, chargeTime, cooldown, Fire()
- CoreAbilityInfo : ScriptableObject [CoreAbilityInfo.cs:6] — ability, displayName, description, icon, DisplayName
- ProjectileAbility : ActiveAbility [ProjectileAbility.cs:4] — Fire()

## Assets/Scripts/MainMenu
- MainMenu : MonoBehaviour [MainMenu.cs:4] — ContinueGame(), NewGame(), OpenSlots(), CloseSlots(), ExitGame(), OpenSettings()
- AreaName [MainMenu.cs:19] — scene, display
- SlotSummary [SaveSlotUI.cs:7] — used, hp, maxHp, lumens, bankedLumens, deaths, kills, playTime, area, ability, talismans
- SaveSlotUI : MonoBehaviour [SaveSlotUI.cs:25] — Bind()

## Assets/Scripts/Managers
- CameraShakeManager : MonoBehaviour [CameraShakeManager.cs:4] — Instance, Shake()
- PauseManager : MonoBehaviour [PauseManager.cs:3] — Instance, IsPaused, RegisterMenu(), RegisterLumenUI(), Pause(), Resume(), ExitToMenu()
- PauseMenu : MonoBehaviour [PauseMenu.cs:3] — Resume(), OpenSettings(), QuitToMenu()
- ShadeSpawner : MonoBehaviour [ShadeSpawner.cs:4]
- TimeManager : MonoBehaviour [TimeManager.cs:5] — Instance, Freeze(), Release(), ReleaseAll(), HitStop()
- WorldReset [WorldReset.cs:5] — Register(), Unregister(), ResetAll()

## Assets/Scripts/Player
- AbilityProjectile : MonoBehaviour [AbilityProjectile.cs:4] — Launch()
- EmberForm : MonoBehaviour [EmberForm.cs:15] — IsFlaring, FlareTint, FlareGlowIntensity
- PlayerAbility : MonoBehaviour [PlayerAbility.cs:7] — CooldownPercent, IsCharging, OnReleased, ChargePercent
- PlayerActiveAbility : MonoBehaviour [PlayerActiveAbility.cs:4] — AimDirection, Equipped, ChargePercent, IsCharging, OnReleased, CooldownPercent
- PlayerAnimation : MonoBehaviour [PlayerAnimation.cs:4]
- PlayerCombat : MonoBehaviour [PlayerCombat.cs:8] — HitFilter, CurrentStability, CurrentAttackScale, CurrentCooldown
- AttackType (enum) [PlayerCombat.cs:153]
- PlayerHealth : MonoBehaviour [PlayerHealth.cs:6] — CurrentHP, MaxHP, LastHitTime, CurrentStabilityState, Update(), TakeDamage(), RefreshMaxHealth(), Heal()
- StabilityState (enum) [PlayerHealth.cs:46]
- PlayerInput : MonoBehaviour [PlayerInput.cs:5] — IsPaused, Movement, JumpPressed, JumpReleased, DashPressed, AttackPressed, AbilityPressed, HealAbilityHeld, HealPressed, InteractPressed, LookUpHeld, LookDownHeld
- PlayerLightGutter : MonoBehaviour [PlayerLightGutter.cs:7] — Instance, Gutter()
- PlayerLook : MonoBehaviour [PlayerLook.cs:3]
- PlayerMovement : MonoBehaviour [PlayerMovement.cs:7] — rb, LastOnGroundTime, LastOnWallTime, LastOnWallRightTime, LastOnWallLeftTime, LastPressedJumpTime, LastPressedDashTime, JumpNumber, DashCharges, DashChargesMax, DashRefillPercent, MoveInput, LastSafeGround, DashStarted, DashEnded, SetGravityScale(), CanSlide()
- PlayerPhysicsData : ScriptableObject [PlayerPhysicsData.cs:6] — gravityStrength, gravityScale, fallGravityMult, maxFallSpeed, runMaxSpeed, runAcceleration, runAccelAmount, runDecceleration, runDeccelAmount, accelInAir, deccelInAir, doConserveMomentum, jumpAmount, jumpHeight, jumpTimeToApex, jumpForce, jumpHangGravityMult, jumpHangTimeThreshold, jumpCutMultiplier, jumpHangAccelerationMult, jumpHangMaxSpeedMult, wallJumpForce, wallJumpRunLerp, wallJumpTime, wallJumpRegrabDelay, wallJumpReturnWindow, wallJumpReturnSpeed, wallJumpReturnMinY, slideSpeed, slideAccel, dashAmount, dashSpeed, dashTime, dashRefillTime, dashCooldown, coyoteTime, jumpInputBufferTime, dashInputBufferTime
- PlayerRespawn : MonoBehaviour [PlayerRespawn.cs:3]
- PlayerState : MonoBehaviour [PlayerState.cs:5] — CurrentState, IsDashing, IsSliding, IsAttacking, IsUsingAbility, IsGrounded, IsFacingRight, IsBusy
- PlayerStateType (enum) [PlayerState.cs:7]

## Assets/Scripts/Player/Slash
- Slash : MonoBehaviour [Slash.cs:3]

## Assets/Scripts/Player/WingBurst
- WingBurstEffect : MonoBehaviour [WingBurstEffect.cs:3]

## Assets/Scripts/Save
- GameAssetDatabase : ScriptableObject [GameAssetDatabase.cs:5] — FindCoreAbility(), FindAbility()
- ProfileEntry [SaveData.cs:7] — profileId, slotUsed, playTime, deaths, kills, saveFile
- ProfileIndex [SaveData.cs:17] — lastUsedProfile, profiles, Get()
- RunSave [SaveData.cs:30] — currentArea, targetEntranceId, maxHp, currentHp, resumeType, resumeScene, resumeId, hasCheckpoint, checkpointScene, checkpointEntranceId, openedCheckpoints, lumens, bundleIds, bundleCounts, shopSoldKeys, shopSoldCounts, strengthLevel, ownedTalismans, equippedTalismans, ownedAbilities, equippedAbility, isDashUnlocked, isDoubleJumpUnlocked, isWallJumpUnlocked, seenEvents, defeatedBosses, brokenWalls, permanentRemoved, droppedLumens, dropScene, dropPosition, runTime
- SaveSystem [SaveSystem.cs:5] — SlotCount, RunFileName(), LoadIndex(), SaveIndex(), HasRun(), LoadRun(), SaveRun(), DeleteRun(), UsedCount(), Compact()

## Assets/Scripts/Settings
- BrightnessApplier : MonoBehaviour [BrightnessApplier.cs:7]
- GameSettings [GameSettings.cs:4] — MasterVolume, MusicVolume, SfxVolume, Width, Height, Window, VSync, Brightness, ScreenShake, OnBrightnessChanged, Load(), SetMasterVolume(), SetMusicVolume(), SetSfxVolume(), SetResolution(), SetWindowMode(), SetVSync(), SetBrightness(), SetScreenShake(), BrightnessExposure, ApplyAudio()
- WindowMode (enum) [GameSettings.cs:16]
- SettingsPanel : MonoBehaviour [SettingsPanel.cs:7] — Instance, IsOpen, Open(), Close()

## Assets/Scripts/Shop
- LumenBundle : ShopGood [LumenBundle.cs:5] — value, price, stockLimit, PriceFor(), SoldOut(), Purchase(), OwnedCount(), StockRemaining()
- Shop : Interactable [Shop.cs:3]
- ShopEntry [ShopEntry.cs:6] — good, limit, shopId, StockRemaining(), SoldOut(), MaxBuyable()
- ShopGood : ScriptableObject [ShopGood.cs:4] — id, displayName, description, icon, Id, DisplayName, PriceFor(), SoldOut(), Purchase(), OwnedCount(), StockRemaining(), PriceAfter(), TotalPrice(), MaxBuyable()
- StrengthUpgrade : ShopGood [StrengthUpgrade.cs:4] — damagePerLevel, maxLevel, baseCost, costIncrease, PriceFor(), PriceAfter(), SoldOut(), Purchase(), OwnedCount(), StockRemaining()
- TalismanType (enum) [Talisman.cs:3]
- Talisman : ShopGood [Talisman.cs:11] — type, amount, price, PriceFor(), SoldOut(), Purchase(), OwnedCount(), StockRemaining()

## Assets/Scripts/UI
- AbilityCooldownUI : MonoBehaviour [AbilityCooldownUI.cs:5]
- AbilityGetUI : MonoBehaviour [AbilityGetUI.cs:6] — Instance, IsOpen, Show()
- AbilitySocketUI : MonoBehaviour [AbilitySocketUI.cs:5] — Bind()
- ConfirmModal : MonoBehaviour [ConfirmModal.cs:6] — Instance, IsOpen, Ask(), Cancel()
- ControlsHint : MonoBehaviour [ControlsHint.cs:7]
- DashPipUI : MonoBehaviour [DashPipUI.cs:5] — Set()
- DebugUI : MonoBehaviour [DebugUI.cs:4]
- HealthBar : MonoBehaviour [HealthBar.cs:8]
- InventoryEntryUI : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler [InventoryEntryUI.cs:7] — Bind(), OnPointerEnter(), OnPointerExit()
- InventoryUI : MonoBehaviour [InventoryUI.cs:5] — IsOpen, Open(), Close(), Toggle(), Refresh()
- AbilityIconBinding [InventoryUI.cs:43] — ability, icon, hideWhenLocked
- LumenUI : MonoBehaviour [LumenUI.cs:6] — ShowThenHide(), Hide(), Show()
- Notification : MonoBehaviour [Notification.cs:8] — Instance, Show(), Hold(), Release()
- NotificationHover : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler [NotificationHover.cs:6] — Set(), Clear(), OnPointerEnter(), OnPointerExit()
- RestPointUI : MonoBehaviour [RestPointUI.cs:6] — Instance, IsOpen, Open(), Close()
- SceneFader : MonoBehaviour [SceneFader.cs:6] — Instance, FadeOut(), FadeIn(), DeathScreen(), SetBlack()
- ShopSlotUI : MonoBehaviour [ShopSlotUI.cs:6] — Bind()
- ShopUI : MonoBehaviour [ShopUI.cs:4] — Instance, IsOpen, Open(), Close()
- StabilityOverlay : MonoBehaviour [StabilityOverlay.cs:5]
- TalismanSocketUI : MonoBehaviour [TalismanSocketUI.cs:5] — Bind()
- Toast : MonoBehaviour [Toast.cs:6] — Instance, Show()
- TravelEntryUI : MonoBehaviour [TravelEntryUI.cs:6] — Bind()
- UIInput [UIInput.cs:3] — AdvancePressed
- UIState [UIState.cs:2] — PanelOpen, CutsceneActive, Busy

## Assets/Scripts/VFX
- AfterImage : MonoBehaviour [AfterImage.cs:6] — Play(), Stop()

## Assets/Scripts/World/Door
- SceneDoor : Interactable [SceneDoor.cs:5]
- SceneEntrance : MonoBehaviour [SceneEntrance.cs:5]
- SceneTransition : MonoBehaviour [SceneTransition.cs:5]

## Assets/Scripts/World
- EffectSpawner : MonoBehaviour [EffectSpawner.cs:3] — SpawnHitEffect()
- InteractPrompt : MonoBehaviour [InteractPrompt.cs:5] — Show(), Hide()
- Interactable : MonoBehaviour [Interactable.cs:6]
- PersistenceType (enum) [PersistentObject.cs:3]
- PersistentObject : MonoBehaviour [PersistentObject.cs:9] — Id, PersistenceType

## Assets/Scripts/World/Lumens
- LumenDropper : MonoBehaviour [LumenDropper.cs:3] — Drop()
- LumenPickup : MonoBehaviour [LumenPickup.cs:4] — IsFlying, SetValue(), LaunchAtPlayer()

## Assets/Scripts/World/WorldObject
- BreakableMoneyBox : MonoBehaviour, IDamageable [BreakableMoneyBox.cs:5] — TakeDamage()
- BreakablePlatform : MonoBehaviour [BreakablePlatform.cs:4] — TriggerBreak()
- BreakablePlatformTrigger : MonoBehaviour [BreakablePlatformTrigger.cs:3]
- BreakableWall : MonoBehaviour, IDamageable [BreakableWall.cs:4] — TakeDamage()
- CheckPoint : Interactable [CheckPoint.cs:6] — Resting, ClearResting(), PlayerAtCheckpoint, CheckpointEntranceId, BeginRest()
- CheckpointDirectory : ScriptableObject [CheckpointDirectory.cs:6] — All, Find(), Discovered()
- Entry [CheckpointDirectory.cs:8] — id, displayName, scene
- MovingPlatform : MonoBehaviour [MovingPlatform.cs:3]
- PlayerShade : MonoBehaviour, IDamageable [PlayerShade.cs:5] — TakeDamage()
- PogoTarget : MonoBehaviour, IDamageable [PogoTarget.cs:3] — PogoMultiplier, TakeDamage()
- RestWave : MonoBehaviour [RestWave.cs:4]
- Reward : Interactable [Reward.cs:5]
- ShortcutDoor : Interactable [ShortcutDoor.cs:4]
- Spike : MonoBehaviour [Spike.cs:6]

## Scenes
- Assets/Scenes/Finish.unity
- Assets/Scenes/MainMenu.unity
- Assets/Scenes/Right.unity
- Assets/Scenes/Shop.unity
- Assets/Scenes/Start.unity

## Prefabs
- Assets/Resources/Managers.prefab
- Assets/Sprites/Tilemap/Void.prefab
- Assets/prefabs/Award.prefab
- Assets/prefabs/Builds/BreakablePlatform.prefab
- Assets/prefabs/Builds/BreakableWall.prefab
- Assets/prefabs/Builds/MoneyBox.prefab
- Assets/prefabs/Builds/MovingPlatform.prefab
- Assets/prefabs/Builds/Mushroom.prefab
- Assets/prefabs/Builds/Spikes.prefab
- Assets/prefabs/Builds/Spikes2.prefab
- Assets/prefabs/Builds/pogohit.prefab
- Assets/prefabs/CheckpointRelated/Checkpoint.prefab
- Assets/prefabs/CheckpointRelated/ResetWave.prefab
- Assets/prefabs/Effect/DashFeathers.prefab
- Assets/prefabs/Effect/WingBurstEffect.prefab
- Assets/prefabs/Enemies/CeilingShooter/CeilingShooter.prefab
- Assets/prefabs/Enemies/CeilingShooter/CeilingShot.prefab
- Assets/prefabs/Enemies/Corpse.prefab
- Assets/prefabs/Enemies/Harpy/Harpy.prefab
- Assets/prefabs/Enemies/KingDeath.prefab
- Assets/prefabs/Enemies/Kiwi/Kiwi.prefab
- Assets/prefabs/Enemies/Pegion/Pegion.prefab
- Assets/prefabs/Enemies/Witch/Portal.prefab
- Assets/prefabs/Enemies/Witch/ProjectileAbilityForEnemy.prefab
- Assets/prefabs/Enemies/Witch/Witch.prefab
- Assets/prefabs/Enviroment/Ashes.prefab
- Assets/prefabs/Enviroment/SeedsParticles.prefab
- Assets/prefabs/Light/BackgroundForLight.prefab
- Assets/prefabs/Light/Global Light.prefab
- Assets/prefabs/Lumen.prefab
- Assets/prefabs/Player.prefab
- Assets/prefabs/PlayerDeath.prefab
- Assets/prefabs/PlayerRelated/PlayerShade.prefab
- Assets/prefabs/PlayerRelated/ProjectileAbility.prefab
- Assets/prefabs/SecretaryBoss/Feather.prefab
- Assets/prefabs/SecretaryBoss/Shockwave.prefab
- Assets/prefabs/Slashes/BigSlash.prefab
- Assets/prefabs/Slashes/Eye.prefab
- Assets/prefabs/Slashes/EyeOfSecretery.prefab
- Assets/prefabs/Slashes/EyeOfShooter.prefab
- Assets/prefabs/Slashes/Slash.prefab
- Assets/prefabs/Slashes/SmallSlash.prefab
- Assets/prefabs/UI/Button.prefab
- Assets/prefabs/UI/Controls Hint.prefab
- Assets/prefabs/UI/InteractPrompt.prefab
- Assets/prefabs/UI/InventoryEntry.prefab
- Assets/prefabs/UI/InventorySection.prefab
- Assets/prefabs/UI/Modal.prefab
- Assets/prefabs/UI/Settings/Dropdown.prefab
- Assets/prefabs/UI/Settings/Options.prefab
- Assets/prefabs/UI/Settings/Section.prefab
- Assets/prefabs/UI/Settings/Slider.prefab
- Assets/prefabs/UI/Settings/Toggle.prefab
- Assets/prefabs/UI/ShopSlotUI.prefab
- Assets/prefabs/UI/Slot.prefab
- Assets/prefabs/UI/TalismanSocket.prefab
- Assets/prefabs/UI/TravelEntryUI.prefab
- Assets/prefabs/UI/UI Canvas.prefab
