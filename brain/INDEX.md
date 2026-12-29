# Bannerlord Brain

- [[horse-nighttime-speed-penalty]] (lesson): Outdoor horses receive a 10 percent nighttime speed penalty; inspect scene time and environment speed factor before blaming battlefield terrain.

- [[ws-campaign-ship-selection-requires-body-mesh-physics]] (lesson): Campaign ship click capsules need a physics body on the tagged body_mesh (X/Y bounds only); use a disabled hull-shape copy there, never move the visual offset onto meta_mesh_component position (crews sink into the deck).

- [[banner-effect-id-must-match-runtime-registry]] (lesson): Stale banner effect ids resolve to null and crash deployment captain tooltips; 1.5.7 uses IncreasedMeleeDamageAgainstMountedTroops.

One durable lesson per note. Grep `**/*.md` for a symptom, API or file name; browse by topic below.

## audio

- [[psai-missing-culture-battle-theme-silence]] (lesson): A replacement soundtrack lacking vanilla's culture battle themes (pagan/combat/nord ids) leaves some battles silent.
- [[ws-psai-duplicate-ids-with-native-soundtrack]] (lesson): Keeping native music alongside a mod soundtrack crashes at startup when the mod reuses Native theme/segment ids with an empty ModuleIdPrefix.

## banners-heraldry

- [[banner-icon-atlas-editing]] (howto): Adding a banner charge means repainting a 512x512 tile in a ui atlas PSD; convention is green fill + RED stroke, padding is per-tile, and an unreferenced slot is not a free slot
- [[banner-key-format-and-32-layer-cap]] (reference): banner_key is 10 ints per layer; the 32-layer parse cap was removed in 1.4.7 but multiplayer still caps at 31; icon 505 covers only 88.3% of its Size box
- [[banner-party-palette-mismatch]] (lesson): bannerlord.party's palette parks duplicate swatches in the game palette's gaps; 8 ids are dead and render 0xDEADBEEF, and the remap is lossless and by hex

## campaign-ai

- [[army-creation-hourly-tick-lifo-shared-cache]] (lesson): AiHourlyTickEvent listeners run LIFO over one shared PartyThinkParams member cache, so a mod that creates armies from a listener can corrupt the cache; Kingdom.CreateArmy is the safe boundary.
- [[mbevent-listeners-run-newest-first]] (lesson): MbEvent<T> prepends listeners, so the newest runs first; a MissionLogic listener always runs before campaign behaviours on the same event and can't post-process what they add.
- [[army-dispersal-noactivewar-check]] (lesson): Army.CheckArmyDispersion disbands armies at 25 percent per hour when the kingdom has no active war; armies created for non-war purposes need a patch.
- [[army-requires-kingdom-use-besiegercamp-setter]] (lesson): A Bannerlord Army with a null Kingdom crashes the player's encounter menu - kingdomless mod factions should put parties in a siege via the public MobileParty.BesiegerCamp setter, not Army
- [[bandits-never-neutral-with-settlements]] (lesson): Vanilla puts bandit factions at constant war with every non-bandit faction, so IsNeutralWithFaction(bandit, kingdom) is always false; a "closest neutral settlement" target picker returns nothing for bandits and they keep their spawn order, piling up at the spawn settlement.
- [[behostileaction-escalates-to-kingdom-war]] (reference): BeHostileAction.ApplyEncounterHostileAction turns a player attack on a same-kingdom party into a kingdom war with -10 relation against the defending leader; EncounterModel.IsEncounterExemptFromHostileActions is the override seam.
- [[campaign-menu-without-wait-zeroes-ai-dt]] (lesson): In vanilla Campaign.Tick a game menu with !IsWaitActive sets _dt = 0 before TickPartialHourlyAi - the calendar keeps running but no party thinks, so armies abandon sieges and hold; park observers in a wait menu
- [[caravan-camel-icon-hardcoded]] (lesson): Vanilla CaravanPartyComponent hardcodes item id "camel" for aserai/khuzait-culture caravans; a mod that strips camels gets an NRE in MobilePartyVisual - fix by aliasing the item in XSLT, not C#
- [[constant-war-peace-loop]] (lesson): IsAtConstantWar short-circuits IsAtWarAgainstFaction before the StanceLink, so MakePeaceAction can never converge - classic infinite "X and Y have made peace" spam
- [[failed-party-path-retried-every-frame]] (lesson): Vanilla DoAIMove re-runs a FAILED path search every frame (PathLastFace only set on success); an unreachable move target costs one full navmesh A* per frame
- [[gathering-army-aibehaviorobject-not-target]] (lesson): A gathering Besieger Army's AiBehaviorObject is a gathering fortress, never the siege target, so "targets goal" tests are false while gathering; and vanilla Defender scoring pulls a whole kingdom onto same-kingdom sieges
- [[invasion-style-party-state-machine-observed]] (reference): Observed phase/threshold behaviour of a CustomSpawns-style invasion party (search, recon, approach, siege abandon at 1.5 strength ratio, cooldown).
- [[mapfaction-wall-blocks-same-kingdom-hostility]] (lesson): Two clans in the same kingdom cannot be at war in vanilla: MapFaction resolves them to one faction, so clan-pair StanceLinks are dead data.
- [[offspring-needs-child-equipment-roster-per-culture]] (lesson): DeliverOffSpring NREs in EquipmentHelper.AssignHeroEquipmentFromEquipment when no EquipmentRoster matches the hero's culture with flags exactly IsLordTemplate|IsChildEquipmentTemplate (+IsFemaleTemplate for girls)
- [[partycomponent-owner-must-be-own-leader]] (lesson): A custom PartyComponent whose party captures a fortification must return its OWN leader hero from PartyOwner (and SetCustomOwner), or ChangeOwnerOfSettlementAction NREs
- [[same-kingdom-mapevent-diplomatically-finished]] (lesson): Vanilla MapEvent.Update ends any battle whose leader parties' MapFactions are not at war (DiplomaticallyFinished, no winner) on its FIRST tick, so same-kingdom battles never resolve or score and the AI re-engages every tick
- [[vanilla-clan-defection-and-relation-drains]] (reference): Vanilla clan defection is a purchase (join+leave value x2 same culture, up to x2.5 when buyer weak, buyer pays up to half their gold) and relations are randomised at new game; sieges, captures and annexation votes drain relation without checking MapFaction
- [[vanilla-garrison-rebalance-on-enter]] (lesson): Vanilla GarrisonTroopsCampaignBehavior.OnSettlementEntered splits garrison men into any same-faction lord party entering a fortification, bypassing mod garrison floors
- [[vanilla-hostility-consumer-sites]] (reference): The list of vanilla code sites that decide whether two parties are enemies, and which are overridable models versus private or non-virtual code.

## campaign-map

- [[nearest-face-search-av-on-excluded-start-face]] (lesson): GetNearestFaceCenterForPositionWithPath native-AVs when the start face's terrain is excluded; pass NavigationType.All's list like vanilla, or nudge to a last valid position.

- [[english-localization-uses-inline-source]] (lesson): English renders inline TextObject source; matching IDs in an English source catalogue do not override native C# dialogue literals.

- [[wanderer-introduction-hardcodes-imperial-capital]] (lesson): Bannerlord 1.5.7 wanderer introductions dereference town_ES4 for IMPERIALCAPITAL; removing that settlement crashes before backstory selection.
- [[campaign-model-seams-for-encounters-and-access]] (reference): Public GameModel overrides that let a mod change encounters, settlement access and army creation without Harmony.
- [[clan-createclan-cadet-spinoff-recipe]] (howto): How to spin a runtime clan off an existing clan in 1.4: Clan.CreateClan, set leader, move the hero, and join the parent kingdom.
- [[runtime-overlay-on-map-terrain]] (lesson): Paint runtime colours over map terrain with small vertex-coloured meshes on vertex_color_mat; decals reject runtime textures and AddTriangle cost is quadratic in mesh size.
- [[herokilled-event-and-clan-leader-handover-race]] (lesson): On a hero death, vanilla's ChangeClanLeaderAction and your HeroKilledEvent handler run in unspecified order; never read Clan.Leader to find an heir.
- [[kingdom-decision-lifecycle]] (reference): How KingdomDecision objects are enqueued, cancelled and resolved, so a mod can add its own decision type.
- [[main-map-override-last-module-wins]] (reference): SandBox.MapScene.GetMainMapModule picks the last active module containing SceneObj/Main_map/scene.xscene.
- [[map-border-entities-bound-camera]] (reference): The campaign camera pan limits, zoom cap and MapDiagonal come from the border_min and border_max entities in the map scene, not from terrain size.
- [[map-settlement-position-two-files]] (howto): A campaign-map settlement's position lives in TWO places that must stay in sync - settlements.xml posX/posY (+gate_pos) and the map scene's settlement capsule parent transform; scene has no BOM, settlements.xml has one
- [[navmesh-river-must-match-terrain-and-mask]] (lesson): Moving river navmesh vertices only changes navigability; visible water and terrain paint come from the river mask, heightmap and river paths, so a bend change needs all of them in sync.
- [[settlement-component-types-no-custom-type]] (reference): Bannerlord 1.4.7 has only Town/Village/Hideout/Retirement SettlementComponents; a castle is Town is_castle="true"; a new settlement type needs C#
- [[settlement-gate-on-non-land-face-pathfinding-av]] (lesson): A native AccessViolation in GetPathBetweenAIFaceIndicesWithRegionSwitchCost during AI distance scoring means a settlement GATE sits on a non-land navmesh face (face index -1); scan Settlement.All for gate face < 0 and move the gate onto land
- [[settlement-nameplate-relation-ints]] (reference): The settlement nameplate relation integer: 0 default, 1 same faction, 2 war, 3 alliance (3 added in 1.4).
- [[settlement-owner-change-details]] (reference): The ChangeOwnerOfSettlementDetail values and what each means, for mods that react to ownership changes.
- [[settlement-scene-binding-by-wall-level]] (reference): Settlement to scene binding via Location scene_name / scene_name_1..3, selected by wall level, falling back to the first.
- [[settlement-shell-prefab-structure-rules]] (lesson): Town/castle prefab shells have a functional subtree (gates, siege anchors, breach) that must not be scaled, retagged or reordered.
- [[siege-vanilla-1-4-facts]] (reference): 1.4 SiegeEvent.Tick makes illegitimate besiegers leave, and ChangeOwnerOfSettlementAction destroys the garrison on BySiege.
- [[campaign-settlement-height-from-terrain-raycast]] (lesson): Campaign-map settlement entities take their Z from a physics raycast on the terrain (Scene.GetHeightAtPoint), not the navmesh; a settlement over terrain below water_level floats, fix by raising the heightmap

## coop-multiplayer

- [[coop-replication-gotchas-for-content-mods]] (reference): What a content mod must expect from a campaign co-op layer: authority gates, exact-type tournament checks, puppet equipment re-rolls and usage-index sync.
- [[coop-server-docker-logs]] (reference): BannerlordCoop dedicated-server logs are Docker json-file logs (UTC, ANSI, wrapped lines) with no Serilog Debug output; convert before grepping
- [[coop-two-prefixes-on-one-method-ordering]] (lesson): When two mods prefix the same method, registration order decides whether a capture/replication prefix sees the call; use HarmonyPriority.

## crafting-items

- [[ai-couches-only-with-widegrip]] (lesson): AI riders almost never couch a lance whose polearm:couch weapon description lacks WideGrip; adding it (as vanilla has) took couched hits from 0 to 31 in one battle.
- [[blade-mesh-origin-inflates-reach]] (lesson): Bannerlord crafted-weapon reach is computed from XML lengths/offsets, not mesh bounds - an off-origin blade mesh silently overstates reach
- [[crafted-weapon-stats-driven-by-weaponflags]] (reference): Bannerlord crafted-weapon speed/damage branch on WeaponDescription WeaponFlags, never on weapon_class; WideGrip without NotUsableWithOneHand is a data trap
- [[crafted-weapons-ignore-tier-override]] (lesson): items.xml tier_override="N" pins the shown tier (and price) of hand-authored items only; crafted weapons get tier from the ItemValueModel, so retier them with an ItemValueModel decorator. Vanilla armour tier saturates at 6
- [[crafting-connector-offset-normalization-method]] (howto): Method for normalising crafting piece connectors across a template: seam sign, scale-weighted cancellation, fallback by removing UsablePieces.
- [[crafting-contact-profile-check]] (howto): Acceptance test for a Bannerlord blade/guard joint is the per-column contact percentage across the blade's base width, calibrated against healthy swords (88-100% @ 0.11-0.15 median gap)
- [[crafting-joint-gap-formula]] (lesson): Bannerlord crafting joint-gap formula, why mesh bounds/seam gaps lie about visible blade-guard gaps, and how to decide which piece owns an offset error
- [[crafting-offsets-are-scale-multiplied]] (lesson): BuildData offsets are multiplied by the CraftedItem's scale_factor, and a Pommel's piece_offset is positive-downward (away from the blade)
- [[crafting-piece-cannot-be-rotated-by-xml]] (reference): A crafting piece's orientation is 100% baked into its mesh - no XML attribute rotates it and the engine places every piece with Mat3.Identity
- [[crafting-template-order-and-icons]] (lesson): The crafting menu sorts templates by StringId (not XML order); icons key off StringId too, so renamed ids need cross-module GenericSprite aliases - with a silent load-order trap
- [[crafting-tool-uniform-scale-bug]] (lesson): Engine rule - non-full_scale crafting pieces scale on the length axis only (full_scale defaults true for Guard/Pommel); a crafting tool that scaled uniformly rendered laterally too fat (FIXED 2026-08-08)
- [[crafting-usage-vs-bench-list-rules]] (reference): Bannerlord crafting - UsablePieces drives the bench list, AvailablePieces drives which weapon usage is emitted; the two are independent, and saves bake in the design
- [[handle-length-drives-both-joints]] (lesson): A Handle's declared length moves the pommel AND guard attach points symmetrically (+/-length/2 about pivot), so length cannot fix one joint without breaking the other - use previous_piece_offset
- [[handle-piece-offset-semantics]] (lesson): For a shaft mesh centred on its origin, hand_to_bottom = length/2 - piece_offset; piece_offset == length/2 puts the hand on the butt and shoves the weapon forward
- [[head-armour-sums-all-slots]] (lesson): Agent ArmorHead (used for Head AND Neck hits) = Equipment.GetHeadArmorSum, which adds head_armor from every armour slot including Cape - bevors/gorgets authored as capes raise head armour
- [[precrafted-item-piece-must-be-in-template-usable-pieces]] (lesson): A pre-crafted item whose piece was removed from the template UsablePieces crashes CraftingOrder.InitializeCraftingOrderOnLoad at campaign start, not at the smithy.
- [[scabbard-anchored-to-blade-pivot]] (lesson): The holster follows the Blade pivot, so a blade seated too deep in the guard drags the scabbard over the cross; reseat by splitting distance_to_previous/next_piece (zero stat change), and never aim for seam == 0
- [[scabbard-holster-mesh-placement]] (reference): A crafted weapon's scabbard is the Blade piece's BladeData holster_mesh, placed at the Blade's own pivot (PiecePivotDistances[0]); two template flags suppress it; body placement and the quiver skeleton branch are unmodellable offline
- [[scabbard-length-families]] (lesson): Scabbard meshes come in fixed length families (about -32/-39/-52/-64 mouth offset); a misfit is the wrong mesh assigned - swap holster_mesh, never trim a shared mesh; colour variants share geometry; tpac names are lowercase
- [[scabbard-mouth-metric-pitfall]] (lesson): Scabbard fit needs TWO reference points - blade.MinY (does it sheathe the blade) and guard.MaxY (does the mouth meet the cross); either alone gives false verdicts and their disagreement is the real signal
- [[split-mesh-seam-is-ragged]] (howto): Splitting one mesh into two crafting pieces - mate halves at ORIGINAL positions (the seam ring is not flat), mirror BOTH halves, restore custom split normals or the seam shades as a hard band, and register the piece in both registries

## engine-runtime

- [[actionindexcache-resolves-eagerly]] (lesson): ActionIndexCache.Create resolves the action index immediately and for good; a static field initialised during module load caches -1 because action types are read later
- [[bannerlord-live-version]] (reference): Identify the installed game version from bin/Win64_Shipping_Client/Version.xml, not DLL metadata or ButterLib's log; verify APIs against shipped DLLs (install was v1.4.8 build 119303 on 2026-08-17)
- [[campaign-perf-measurement-method]] (howto): Howto - measure campaign-map frame cost with a temporary Harmony Stopwatch probe loaded through the debugger, and the pitfalls (inclusive times, warmup, drift, unmatched baselines).
- [[wreckage-parallel-tick-thumbnail-cache-race]] (lesson): More than 16 map battle wreckages make vanilla 1.5.7 build wreckage flag banners on parallel threads and corrupt the unlocked thumbnail-cache Dictionary (NRE in BannerPersistentTextureCache.OnCreateTexture on save load); serialize ThumbnailCacheManager.CreateTexture with a re-entrant prefix lock
- [[setphysicsstate-is-visibility-coupled]] (lesson): GameEntity.SetPhysicsState(false) hides the entity as well as disabling its rigid body - the native call drives both, and the managed override is empty so C# reading cannot reveal it

## gabs-debugging

- [[gabp-non-ascii-request-desyncs-bridge]] (lesson): a GABS call with a non-ASCII argument ("Brézé") stalls the bridge forever while the game runs on; Lib.GAB compares byte Content-Length to char length. Use string ids.
- [[gabs-menu-lists-hidden-options]] (lesson): menu/get_current lists hidden game-menu options as enabled and select_option runs them; a crash reached through an off-screen option (or a kill-all cheat) is a harness artifact until it reproduces through visible options.
- [[gabs-menu-during-mission-end-hangs-loading]] (lesson): a GABS menu choice fired while a mission is still ending leaves the loading screen up forever; rgl log silence inside a mission is not a hang, check a screenshot or FPS.
- [[gabs-tournament-watch-round-double-start]] (lesson): calling the tournament watch/join VM method through GABS during a live match starts a second match and a mod controller crashes natively; count AddTeam lines per "Match is over" before blaming tournament code.
- [[cdb-native-av-capture-method]] (howto): How to capture and read a native access violation in TaleWorlds.Native using cdbX64 without Rider, including the non-invasive sampling variant.
- [[clr-exception-breakpoints-needed-to-catch-silent-death]] (howto): Without CLR exception breakpoints a managed crash in Bannerlord leaves no dump and no log; set them (and a stop-on-first-chance AV capture for native faults).
- [[load-save-during-mission-crashes]] (lesson): Loading a save while a mission is open, even in deployment, nulls Mission.Current mid-tick and crashes in DetachmentManager.TickDetachments; leave the mission first, then load.
- [[dead-game-looks-like-unhit-breakpoint]] (lesson): A dead game looks exactly like a breakpoint that has not fired; poll Get-Process/games_status/debug session at least every 60s during any wait, and collect death evidence once the process is gone.
- [[debugger-pause-kills-gabp-game]] (lesson): Pausing Bannerlord in a JetBrains debugger for more than ~30s while GABS is connected makes the game exit silently on resume; GABS also deletes bridge.json on disconnect; root cause is an unhandled "Connection is not active" in Lib.GAB async void OnMessageReceived, also hit by a GABS call during a shader-compiling mission load
- [[gabp-bridge-stall-while-game-runs]] (lesson): The GABP bridge can stop answering for good while the game keeps ticking; check Mission.CurrentTime and EngineFrameNo at an anchor before calling it a freeze or taking a hang dump.
- [[gabp-persistent-relay-for-playtests]] (lesson): Scripted playtests must hold ONE GABP session through a local relay (bannerlord-gabs-start/scripts/gabp_relay.py); a connect-per-call client crashed a live game three times; '|' in arguments needs JSON over HTTP
- [[rider-eval-endgame-threadabort-kills-game]] (lesson): Calling EndGame (or any state transition) from a Rider evaluation times out, the evaluator aborts the thread, and the ThreadAbortException kills Bannerlord; leave missions via UI/GABS.
- [[rider-hot-reload-edits-running-game]] (lesson): Saving a .cs file during a Rider debug session hot-reloads it into the live game; state left by the old code (caches, array sizes) can make the new code throw and kill the session.
- [[evaluate-in-debugger-without-freezing-the-game]] (lesson): Never put logging breakpoints (or {this} log messages) on per-frame paths; let the battle run, then take snapshots from a throttled once-per-second main-thread anchor and check Mission.Current.CurrentTime advanced
- [[gpu-device-suspended-is-environmental]] (lesson): The D3D11 "GPU device instance has been suspended" dialog is a system-wide GPU reset (here, a second Bannerlord compiling shaders under memory pressure), not a mod or scene bug; re-test alone before blaming the scene.
- [[gabs-auto-pauses-on-pursuit]] (lesson): The GABS bridge mod stops the campaign clock when a hostile party starts chasing the player - a bare-map stop with no UI is the bridge, not vanilla
- [[gabs-load-save-forbidden]] (lesson): Never use the GABS core/load_save tool - from a running campaign it hung the loading screen forever; load saves through the in-game Load Game menu
- [[gabs-load-save-in-campaign-hangs-gamestatemanager]] (lesson): GABS load_save inside a campaign starts the new game on the old, unticked GameStateManager (SandBoxGameManager stuck at step 0); vanilla pops the screen, cleans states and switches to the global manager first; load from the main menu
- [[hung-game-sampling-with-cdb]] (howto): Sample a hung game with cdb -pv (~12 s per stack sample, ~56 s full dump to a drive with space) plus SOS heap queries; dotnet-trace/dotnet-dump do not apply to .NET Framework 4.7.2; PerfView needs elevation
- [[gabs-test-harness-traps]] (reference): Stale module ids boot plain Native silently, BetterExceptionWindow must follow Harmony or ButterLib blocks with a modal, GABS core/new_game picks the vanilla Sandbox option, a hung game leaves room for only one more; missions paused by map speed 0, EndMission after a lost battle, partial army spawn, morale-0 desertion
- [[gabs-on-1-4-7]] (howto): GABS/GABP works on Bannerlord 1.4.7 with the stock v1.3.13 DLL once MCM and UIExtenderEx are installed and module order is right; old per-version path tables are outdated
- [[gabs-start-launches-wrong-install]] (lesson): A GABS games_start pointed at an obsolete install produced a phantom "crash on save load" defect; the MCP server caches config at startup, and a pinned port means no bridge.json is written
- [[gabs-ui-driving-traps]] (reference): Small GABS UI-driving traps: arguments key name, save-list widgets, crafting-screen saves, click_widget exceptions, missing MCM.
- [[resuming-from-first-chance-exception-kills-process]] (lesson): Resuming after a paused vanilla first-chance NRE (NavalDLC, PatrolParty) can silently kill the game, so inspect and stop instead.
- [[rider-breakpoint-condition-no-ampersand]] (howto): In Rider conditional breakpoints `&&` is parsed as a format specifier; use null-conditional operators instead, and find bad XML with a conditional breakpoint in LoadXml.
- [[rider-skips-exception-caught-by-reflection-invoke]] (lesson): Rider does not stop on an NRE thrown from a Gauntlet UI command or other reflection-invoked method (CORDBG_E_CODE_NOT_AVAILABLE in idea.log, auto-resume, game dies); read rgl_log_errors and use a line breakpoint
- [[rider-eval-pause-looks-like-hang]] (lesson): A debugger pause (breakpoint, first-chance exception, eval) stops the whole game process and makes GABS calls time out, which looks exactly like a hang.

## harmony-patching

- [[early-patching-encounter-menu-behavior-static-ctor]] (incident): Patching EncounterGameMenuBehavior members during OnSubModuleLoad forces its static constructor, which calls GameTexts.FindText before it is initialised, giving a TypeInitializationException on save load.
- [[harmony-prefix-hidden-by-jit-inlining]] (lesson): A prefix on a small method can be inlined into an already-patched caller and never run in Release, yet run under a debugger; patch a non-inlinable choke point and verify without a debugger
- [[harmony-patch-failure-kills-game-silently]] (lesson): An exception while applying a Harmony patch in OnSubModuleLoad (e.g. AmbiguousMatchException from AccessTools.Method on an overloaded method) exits Bannerlord with no log, dump or debugger pause; test patches offline first

## meshes-textures-assets

- [[banner-icon-psd-autoimport]] (lesson): Bannerlord's asset watcher rebuilds ui _tex.tpac AND the RuntimeDataCache .rdc within seconds of a PSD write, so a one-tile edit is a 3-file commit and the .rdc is raw RGBA you can diff
- [[blender-fbx-roundtrip-breaks-scale]] (lesson): Blender FBX export silently rescales Bannerlord meshes 100x in game unless apply_scale_options is FBX_SCALE_ALL/UNITS; the importer applies Lcl Scaling and ignores UnitScaleFactor; audit/render tools cannot detect either failure
- [[cannonball-pile-white-is-ao-coef]] (lesson): Washed-out white spheres on a stone_pile_deformer material trace to the Ambient Occlusion Coef, not the diffuse/specular textures
- [[fbx-edits-need-tpac-reimport]] (lesson): Editing a source FBX changes tool renders at once but the game loads the compiled _geo.tpac - re-import through the Modding Kit before trusting in-game results; shipped tpacs can be mirrored vs their FBX
- [[fbx-import-root-package-path-error]] (lesson): Modding Kit refused a NEW FBX at the AssetSources root ("Package path must contain /Assets/ element"); the same FBX in an AssetSources subfolder imported fine
- [[fbx-import-unique-internal-names]] (lesson): An FBX that reuses existing mesh names imports as an EMPTY package, and reimport keeps obsolete skeletons and animations. Use unique internal names for additive imports. 184 morph keys for 200 frames is normal
- [[fbx-reexport-must-preserve-material-names]] (incident): A Blender FBX re-export renamed materials (wood -> wood.001); restore exact material names and slot mapping or the compiled asset changes.
- [[invisible-mesh-is-scale-not-shader]] (lesson): A mesh that renders in the modding tool but is invisible in game is usually millimetre-scale; measure the compiled tpac bbox (LZ4-compressed geometry) first, and fix via meta_mesh_component scale
- [[material-without-use-specular-looks-matte]] (lesson): A material whose saved flags omit use_specular samples no specular map, so identical textures still look matte; metallic versus standard workflow also changes reflection.
- [[mesh-material-from-later-module-warning]] (lesson): Editor "Unable to find material for mesh X.N" = submesh N binds a material from a module that loads later; move the mesh package (.tpac + .rdc) into the material's module, since scenes can place meshes from any module
- [[nested-prefab-definitions-need-prefab-links]] (lesson): Loose editor nested prefabs need prefab_link identities on scripts, entities and components; XML well-formedness alone does not prevent native startup crashes.
- [[override-mesh-module-material-warning]] (lesson): A module mesh replacing a vanilla mesh by name warns "Unable to find material" for every submesh bound to the module's own materials; rename the meshes and redefine the vanilla prefab under its own name
- [[override-material-texture-name-order]] (lesson): Editor applies a module's vanilla-name overrides alphabetically; an override material whose own texture sorts after it pops "Unable to find Diffuse Texture"; rename the texture in the Resource Browser (keeps GUID)
- [[reimport-keeps-second-material]] (lesson): Modding Tools FBX reimport rebinds the primary material (slot 1) by FBX name but keeps the stale SecondMaterial (slot 2) GUID; audit slots separately and judge "white mesh" from slot 1
- [[tpac-material-binding-trailer]] (lesson): A mesh's material binding is a length-prefixed name in the _geo.tpac trailer; "default" means no material was bound and the mesh renders flat grey - fix it in the Modding Tools, never by binary patching
- [[tpac-png-export-drops-bc1-alpha]] (lesson): TpacTool v1.3 PNG exports can lose BC1 cutout alpha; validate actual alpha pixels or preserve the original DDS before reimporting billboard textures.
- [[rdc-texture-mip-layout]] (reference): a DXT texture .rdc is a header ending FAFAFAFA 00 (165 B on a 16k DXT5) then the raw mip chain largest first, sub-4px mips one block each, no pixel checksum; decode and patch in place

## missions-battles

- [[ai-attack-direction-and-thrust-tip-are-native]] (lesson): The AI's swing-vs-thrust choice and ThrustTipHit are native with no managed hook; the AI ignores target armour, and only the last ~0.3 m of a 3.3 m spear counts as tip, so non-tip hits track how close fighters stand.
- [[formation-speed-cap-makes-cavalry-trot]] (lesson): GetDesiredSpeedInFormation caps charging riders until about 2x top speed in metres from the enemy, so AI cavalry hits at a trot; the only switch is global, a Harmony postfix can lift it for charging cavalry.
- [[blow-magnitude-capped-at-500]] (lesson): ComputeBlowMagnitude clamps a blow's weapon-scaled magnitude to 500 before armour, so magnitude boosts (CalculatePassiveAttackDamage) are clipped; scale post-armour damage in ApplyDamageAmplifications.
- [[tactical-charge-infantry-bracing-is-dead]] (lesson): BehaviorTacticalCharge sets _chargeState = Bracing but returns Charging, and CalculateCurrentOrder writes Charging back the same tick, so AI infantry never halts to brace (1.2.12-1.5.7).
- [[navmeshless-order-position-is-moved]] (lesson): MovementOrder swaps a navmeshless or out-of-bounds order position for a nearer alternate, so the formation silently stops short; check boundary AND WorldPosition.GetNavMesh().
- [[cavalry-tactical-charge-never-reforms]] (lesson): From 1.3.15 BehaviorTacticalCharge skips its charge-past/reform cycle for cavalry, but native ChargeToTarget already rides the formation through and back; a subclass added before first spawn is the one SetBehaviorWeight finds
- [[detachment-churn-on-long-paths]] (lesson): While a formation has joined a UsableMachine, DetachmentManager swaps the slot's walker for anyone with a lower straight-line cost, so long or multi-level walks never arrive; not joining stops it but loses vanilla's seating step
- [[stealth-prison-break-guard-vision-and-cover]] (reference): Prison break spawns 8 guards on stealth_agent patrol points; guards see through an ~85 degree lit cone; vanilla stealth dungeons hide the player with plain crates/barrels (crate ~0.7 m), not StealthBox volumes
- [[field-battle-spawn-outside-walk-area-deployment-nre]] (lesson): Battle-set spawn entities outside the walk_area give a degenerate deployment zone, and the first agent spawn NREs in MBMath.IntersectRayWithPolygon via DefaultTeamDeploymentPlan.GetPathDeploymentBoundaryIntersection
- [[agent-apply-damage-model-decorator]] (lesson): AgentApplyDamageModel.CalculateDamage is non-virtual but dispatches every step through MissionGameModels.Current, so a decorator added with AddModel can override ApplyGeneralDamageModifiers etc. - no Harmony patch needed
- [[formation-detachments-includes-strategicareas]] (lesson): Formation.Detachments is not a machine list - ArrangementOrder.TickOccasionally keeps joining every StrategicArea near the formation's OrderPosition, so sizing a crew pool off Detachments.Count runs away
- [[formation-transferunits-selective-pop-uses-stale-orderposition]] (lesson): Formation.TransferUnits with useSelectivePop pops the units nearest the TARGET formation's OrderPosition, and an empty target's order position is stale-copied from the source on first transfer
- [[lordshall-defender-slots-filtered-by-navmesh]] (reference): In the lord's-hall siege mission, archer spawn helpers are kept only if on an enabled navmesh face, and SpawnTroops dereferences the chosen slot with no null check.
- [[vanilla-blow-damage-formula]] (reference): DefaultStrikeMagnitudeModel.ComputeRawDamage - 50/(50+armour) scaling plus a flat armour subtraction per damage type (cut 0.5, pierce 0.33, blunt 0.2) blended by blunt factor; makes high armour near-immune to cuts
- [[hideout-mission-runs-in-stealth-mode]] (lesson): HideoutMissionController puts the whole hideout mission in MissionMode.Stealth (decompiled as (MissionMode)4), yet agents still spawn with battle equipment
- [[siege-assault-walls-vanilla-behaviour]] (reference): Vanilla BehaviorAssaultWalls - ClimbWall moves to the wall middle so rear ranks idle at the ladder feet, TakeControl only once the lane is undefended (<15), MoveToGate opens the OUTER gate, no breach formation ever attacks an inner gate; FormationAI weight scoring and side flips
- [[agent-scripted-position-steering]] (howto): Steer single agents of an AI formation with Agent.SetScriptedPosition (vanilla ClimbingMachineDetachment pattern) and release with DisableScriptedMovement; skip machine users; a formation charge lets every man pick his own route
- [[path-distance-start-from-agent-not-median]] (lesson): GetPathDistanceBetweenPositions fails from a formation median off the navmesh; start from the nearest agent's GetWorldPosition and probe several points, one can sit on a no-path patch
- [[siege-lane-formation-split-locks-once-inside]] (lesson): Vanilla evens the siege lane formations only while no attacker is inside (IsConvenientForTransfer); with walls breached at the start one breach takes all the infantry - move men yourself, after deployment

## modding-tools-editor

- [[animation-clip-rename-breaks-resources]] (lesson): Renaming a freshly authored animation clip in the Modding Kit (1.4.8) produced invalid resource resolution and unusable caches; keep the autogenerated clip name.
- [[bannerlord-source-mcp-1_4_6-workaround]] (howto): When several Bannerlord source-search MCP servers (one per game version) are configured but only the oldest registers as a tool, reach the others by POSTing JSON-RPC straight to their port
- [[editor-copy-asset-across-modules]] (howto): Copy another module's material into this module with Duplicate, Rename, context-menu Cut and Paste (Ctrl+X fails). Also: the multi-file picker truncates at about 255 characters, the changed-file popup can miss files, and the inspector auto-fills _n/_s
- [[editor-rename-drops-texture-cache]] (lesson): A native rename deletes the texture's .rdc. Reimport and Save do not rebuild it; an editor restart does. "File read failed! verify your installation" means that cache file is missing
- [[material-texture-pick-native-av]] (lesson): Picking a texture for a material slot crashed the editor at Native.dll+0x907ca8 (unchecked name lookup). Fixed by renaming the texture via a temporary name to lowercase, then restarting. Check Event 1000 as well as the RGL log
- [[skinned-material-on-bent-mesh-render-assert]] (lesson): 1.5.7 editor dies at Native.dll+0x11dc5d (no CLR exception) = deliberate kill after a bone-frame renderer assert; trigger was a *_skinned material on one LOD of a mesh_bender child. Includes the cdb capture recipe (watchdog, doubled backslashes, dump first, RTTI walk to the rglMesh name)
- [[navmesh-studio-tool]] (reference): The user's navmesh studio (env BANNERLORD_NAVMESH_STUDIO) - read/edit/generate suite for any scene navmesh.bin; usage, limits (terrain-only generate, no weld, GUI cannot add faces) and launch gotcha
- [[submodule-source-recovery-by-decompile-diff]] (howto): How to recover and verify lost C# source from deployed DLLs - ilspycmd -p, then diff decompile-vs-decompile of the live build to cancel decompiler noise; grep binaries case-insensitively

## navmesh

- [[campaign-navmesh-river-lake-conventions]] (reference): How vanilla Main_map navmesh models rivers, lakes, fords and sea: quad ladders, terrain-following +0.4 m, no transition type.
- [[campaign-navmesh-terrain-type-ids]] (reference): Campaign map navmesh g3 terrain-type enum (1 Plain ... 25 UnderBridge) and code facts about water types.
- [[campaign-position-is-vec2-plus-onland-flag]] (reference): CampaignVec2 stores a Vec2 plus an IsOnLand flag and selects the navmesh face by that flag, so land and water layers may overlap in 2D.
- [[lz4-reencode-not-byte-identical]] (lesson): A navmesh or terrain file recompressed with a different LZ4 encoder decompresses identically but differs byte for byte, so byte-compare payloads, not files.
- [[navmesh-bridge-deck-over-water-construction]] (reference): How a campaign-map bridge is modelled in navmesh - a terrain-1 convex quad deck laid over retained river/underbridge water faces, with an intentional 0.17 m vertical split.
- [[navmesh-bridge-two-bank-route-gate]] (howto): Howto - prove a bridge deck is usable by walking the passable-face graph from the deck to land on both banks, using the terrain ids the real party navigation model accepts.
- [[navmesh-duplicate-corner-face-crash]] (lesson): A navmesh face whose corner list repeats a vertex (zero-area quad) leaves a NULL link slot and the native loader AVs at Native+0x4140D7; the repair is uniquely determined by the orphaned edges
- [[navmesh-editor-runtime-acceptance-checklist]] (howto): Editor/runtime checks to run on a modified campaign navmesh before calling it accepted; static audits are not a substitute.
- [[navmesh-face-field-meanings-g1-g6]] (reference): What each navmesh face field means: g1/g2/g4 constants, g3 face id or terrain type, g5 scene-level mask, g6 flag.
- [[navmesh-faces-must-be-tris-or-quads]] (lesson): Bannerlord navmesh faces may only have 3 or 4 vertices; an n-gon parses fine offline but crashes the game natively during navmesh load, before "NAV_MESH: load finished
- [[navmesh-fragmentation-is-not-a-crash-cause]] (reference): A valid navmesh can still be heavily fragmented (many tiny islands) - a pathfinding quality concern, not a crash cause; benchmark component counts against peers and vanilla
- [[navmesh-g3-differs-campaign-vs-scene]] (lesson): g3 is a dynamic face id in scene navmeshes but a terrain-type enum in the campaign Main_map navmesh.
- [[navmesh-g5-level-bits-must-cover-all-castle-levels]] (lesson): Siege navmesh connector faces tagged with only level_1 vanish at castle level 2/3 and shatter the sheet into unreachable islands; sweep for faces with siege but not all level bits
- [[navmesh-g5-scene-level-mask-not-island]] (lesson): g5 is a signed scene-level visibility bitmask (base/level_1..3/civilian/siege/looted), not an island or group id.
- [[navmesh-level-mask-must-match-mission-mask]] (lesson): A mission loads only navmesh faces whose g5 level bits match the mission mask; a scene whose faces lack the siege bit loads one face and every query returns -1.
- [[navmesh-load-validation-checklist]] (howto): Howto - offline integrity checks to run on a navmesh.bin before deploying (header sizes, face arity, edge ownership, isolated vertices, round trip, water components, SHA backups).
- [[navmesh-presence-probe-in-rider]] (howto): Only Scene.GetNavigationMeshForPosition reliably answers "is there navmesh here" from the Rider evaluator; GetGroundZ is physics height and most path APIs are broken or lie
- [[navmesh-reverse-engineering-decompress-first]] (lesson): Never reverse-engineer RNM1/ZGR6/OK01 by diffing the file bytes: the body is LZ4, so diffs show compression artefacts, not structure.
- [[navmesh-sliver-dissolve-cleanup]] (howto): Howto - remove needle faces by dissolving the shared edge of two same-terrain triangles into a convex quad, preserving exact XY footprint; thresholds used.
- [[navmesh-surgery-rules-for-existing-meshes]] (howto): Rules that kept a large navmesh edit safe: area overlap, constrained triangulation, stable ids, shape gates, no component merges.
- [[navmesh-vertex-touch-is-not-an-edge-connection]] (lesson): Two navmesh faces that share only a vertex are not connected; the engine walks shared edge ids, so T-junctions create orphan islands.
- [[navmesh-xy-overlap-classification-gate]] (howto): Howto - classify every XY edge crossing/overlap/T-junction in a navmesh by owning-face terrain ids; dry/dry, water-only, coplanar and T-junction classes must be zero.
- [[nmg8-navmesh-prefab-format]] (reference): The prefab navmesh imported by Scene.ImportNavigationMeshPrefab is an uncompressed triangle NMG8, distinct from the RNM1 polygon navmesh.
- [[nmg8-nmg9-scene-navmesh-format]] (reference): Decompressed NMG8/NMG9 polygon navmesh layout: vertices, 24/20 byte edges, variable-size face records with fields g1-g6.
- [[rnm1-container-format]] (reference): RNM1 navmesh.bin container layout: header, runtime-pointer garbage, LZ4 raw block stream holding an NMG8/NMG9 payload.
- [[siege-breach-merge-separate-stale-edge-crash]] (lesson): A breached WallSegment's MergeFacesWithId/SeparateFacesWithId leaves an enabled face with a null or self-looping edge when rubble shares edges with properGround; the path finder AVs at Native+0x503e90/+0x5009ee when a path goal lies on that face. Fix: properGround ids -1 where ground and rubble are welded, else vanilla rubble shape.
- [[siege-dynamic-navmesh-id-convention]] (reference): Siege-scene navmesh g3 conventions: 1 inside castle, 2 approach, 7 gate, ladder drop ids, reserved dynamic range.

## saves-serialization

- [[party-component-owned-identity-pattern]] (decision): Persist per-party custom state on the PartyComponent itself, rebuild any registry at first tick, and never persist derived data.
- [[saveable-type-definer-ids]] (lesson): Each mod needs its own SaveableTypeDefiner base id and must keep ids stable; custom decision outcomes use consecutive ids.
- [[vanilla-save-container-definitions]] (howto): Vanilla SaveableCampaignTypeDefiner already registers most common generic containers; check it with ilspycmd before adding ConstructContainerDefinition to a mod's definer
- [[truncated-save-source-array-not-long-enough]] (lesson): "Source array was not long enough" right after "LoadContext::Load Strings" means the .sav is truncated; confirm the deflate stream ends early.

## scenes-xscene

- [[editor-save-regenerates-terrain-bin-from-ok01]] (lesson): Opening a scene in the editor and saving rebuilds terrain.bin from terrain_ed.bin; patch both or back up terrain.bin first.
- [[flora-bin-flr2-format]] (reference): flora.bin (FLR2) record layout and the ground-clearance caveat when transplanting flora.
- [[joust-scene-generation-from-donor-scene]] (howto): Generating a joust/tournament scene from a donor scene plus a navmesh produced through the navmesh studio API.
- [[usable-place-off-navmesh-is-disabled]] (lesson): MissionAgentHandler deactivates any tagged UsablePlace/Chair point with no navmesh face under it; spawns on that tag fall back to npc_common_limited and AgentNavigator.SetTarget is refused, so sit points need navmesh under the seat.
- [[missing-commonareamarker-crash]] (lesson): A town scene whose common_area_N entities lost their CommonAreaMarker script registers zero common areas and crashes a civilian mission ~4 s in (AV reading 0x128 in TaleWorlds.Native); restore the script block
- [[disabled-terrain-agent-fall-throws-to-z1000]] (lesson): With <terrain enabled="false"/>, an agent that briefly loses its floor is set to z=1000 by the engine and thrown out of the scene; keep the terrain enabled with node_size >= 20.
- [[prison-break-stealth-scene-requirements]] (lesson): Since 1.3 the prison break is a stealth mission; its scene needs sp_prison_break, sp_prison_break_prisoner and ≥8 DynamicPatrolAreaParent/PatrolPoint areas each for stealth_agent and prison_break_reinforcement_point on the prison_break level.
- [[ok01-orientation-and-palette-traps]] (lesson): OK01 vertex and node order are transposed relative to ZGR6, masks are per-node unions, and the layer palette is sparse and keyed by name prefix.
- [[ok01-terrain-ed-format]] (reference): OK01 terrain_ed.bin (editor-only terrain source) layout: header, column-major nodes, normals, heights, sparse weight layers.
- [[raycast-collision-roots-must-follow-relocated-art]] (lesson): Selection colliders (bo_sphere_collider, raycast-only) on campaign settlements keep stale positions when art is compacted; relocate them with the art.
- [[ai-barrier-use-stock-prefab]] (lesson): Editor barrier prefabs (_barrier_ai_*, _barrier_*) do not stop agents walking off a ledge in game; use real collision geometry such as a parapet mesh
- [[prt-border-probes-set-baked-lighting-box]] (lesson): the bright patch over part of a scene in the editor is the baked-lighting (PRT) probe box; two prt_border_probe entities are its corners; move one, then bake again or grow prt_data.bin (PRT4 layout in the note); hand probe edits live in ProgramData PrtEditData (PRT5) and a full re-bake loses them
- [[flora-bounding-rect-follows-border-posts]] (lesson): flora_bounding_rect is the bbox of the border_soft posts, written by the editor on save; it is not the bright patch in the editor
- [[fall-fixes-check-scene-geometry-first]] (lesson): Before placing a barrier or navmesh fix for falls, classify the spot from the scene's geometry: an interior navmesh edge is a walkway or doorway, a border edge can be a wall, a visual floor can hide a collision hole, and a navmesh edge does not hold pushed bodies
- [[siege-attacker-spawn-inside-deployment-boundary]] (lesson): sp_attacker_infantry must lie inside the attacker deployment hull, or attacker spawning throws a NullReferenceException in MBMath.IntersectRayWithPolygon
- [[siege-archer-position-inside-deployment-boundary]] (lesson): An attacker archer post outside the attacker deployment hull can make the AI archers flip facing every tick in deployment (LookAtEnemy + boundary loop, DADG Lancaster); vanilla puts 193 of 233 posts outside the hull, so fix only where it is seen
- [[siege-defender-archer-positions]] (lesson): Siege defenders make one ranged formation per archer_position entity and march it there; one position on the courtyard floor puts all archers in the courtyard
- [[scene-composer-workflow]] (howto): Programmatic scene composition: SceneBuilder API, outputs, heightmap indexing, and the GUID-subset assertion.
- [[scene-entity-levels-require-all]] (lesson): An entity with several assigned scene levels appears only when the mission contains ALL of them.
- [[scene-minimum-entities-battle-scene]] (reference): Minimum content for a loadable battle scene (terrain, flora stub, navmesh, borders, spawn set, tactical regions, sound/reflection).
- [[scene-registration-by-folder-name]] (howto): The engine finds a scene by folder name in any active module's SceneObj; custom battle menu entries come from a SubModule.xml node.
- [[scene-support-files-references-atmosphere-probes]] (reference): Companion scene files: references.txt manifest, atmosphere.xml, prt_data.bin - what is known about whether they are required.
- [[scene-transforms-lack-mesh-bounds]] (lesson): Scene (xscene) entity transforms give origins/yaw/scale but no mesh extents; nested entities compose parent transforms and some use non_orthogonal_rotation_mat, so bridge spans and building footprints cannot be derived from scene data alone.
- [[scene-water-authoring]] (reference): Scenes get water from a global water_properties plane or from local water_plane/water_body entities; 1.4.8 added choppiness and a non-naval material override; a terrain re-save can silently drop rivers.
- [[siege-scene-hard-requirements]] (reference): What a campaign siege scene needs to load and function, ordered by failure risk.
- [[reimported-vanilla-texture-loses-for-terrain-flag]] (lesson): A mod's re-import of a vanilla texture overrides it with default flags, dropping for_terrain; terrain using it shows white/dark squares, editor warns, can crash on a season switch
- [[terrain-layer-flora-is-per-season]] (lesson): Terrain-layer flora (trees, grass, rocks) is defined per season in each layer - empty <meshes/> in fall/winter/spring means no flora that season, it does not inherit summer
- [[terrain-flora-weight-offset-threshold]] (lesson): Scene grass/bushes are usually terrain-layer flora - a layer mesh spawns only where the weight mask exceeds weight_offset*255; cap the layer below that, never zero it (it often paints the ground texture too)
- [[terrain-normals-derivable-from-heights]] (howto): Terrain normals can be recomputed from heights by central differences; the ZGR6 NRML PNG is not a usable source for OK01.
- [[xscene-byte-preserving-span-edits]] (howto): Edit a huge .xscene by byte spans (Expat offsets), hash-pinned and failure-atomic, instead of re-serialising the XML.
- [[xscene-declares-level-bit-mapping]] (reference): scene.xscene declares its own <levels> mask bits - never assume a base/level_1/level_2/civilian/siege bit order when decoding navmesh g5; enablement is AND across mission-type and level bits
- [[xscene-editor-vs-runtime-data-split]] (reference): Bannerlord scenes store terrain/entities twice - editor source (terrain_ed.bin OK01, edit_mode_data) and runtime (terrain.bin ZGR6, other xscene nodes); editing only the runtime half leaves the game fine but the editor stale, and an editor save destroys the runtime work
- [[xscene-file-byte-format]] (reference): scene.xscene exact text format: CRLF, tab indent, no BOM, self-closing tags without a space; round-trip serialisers change it.
- [[xscene-orphan-group-guid-crash]] (incident): An edit_mode_data group_object_guid not declared in editor_data crashes the Modding Kit editor with a native AV on scene load while the game runs fine; fix by declaring the group
- [[xscene-terrain-node-records-must-match-terrain-bin]] (lesson): The xscene <terrain><nodes> records size the engine's buffers; stale or partial records cause out-of-bounds reads and a native crash on scene load.
- [[zgr6-phym-layer-index-cells]] (reference): PHYM nodes are per-cell layer indices (0-based into xscene layer list); 0 is a safe uniform fill; not derivable from WGHT.
- [[zgr6-terrain-bin-format]] (reference): ZGR6 terrain.bin layout: five LZ4 sections (MIDX/HGHT/NRML/WGHT/PHYM), node tables, per-node encodings.
- [[zgr6-wght-needs-16-slots]] (lesson): Every WGHT node must carry all 16 slot entries; fewer makes the loader read past the node buffer (access violation on scene load).
- [[deployment-point-on-civilian-level-crashes-visit]] (lesson): A DeploymentPoint tagged with the civilian level loads in town/castle visits with no siege weapon under it; SetBreachSideDeploymentPoint then throws an NRE at mission start. Deployment placeholders take siege + level_1..3 only.
- [[terrain-forest-layer-trees-bury-settlements]] (lesson): campaign-map terrain layers with tree meshes grow trees on settlements; clear the layer paint (not only flora.bin) around towns, castles and villages

## siege-machines

- [[ai-standing-point-reach-half-metre]] (lesson): A walking AI uses a standing point only from within 0.5 m and 1 m of height; a point against a collider or past a navmesh edge is never seated and its mover holds it forever; seat a mover stalled next to it
- [[artillery-detachment-weight-gated-on-ammo-point]] (reference): A siege weapon using GetDetachmentWeightAuxForExternalAmmoWeapons decides its detachment weight ONLY from the can_pick_up_ammo standing point; the pilot seat and HasAmmo are ignored, so a dead gunner is never replaced
- [[campaign-siege-engine-registration-numbers]] (reference): Native campaign siege machine type ids 0-7 are reserved; custom machines use 8 and up, and the map-icon projectile bone index depends on the skeleton.
- [[reloader-frozen-at-ammo-point-gate-hypothesis-falsified]] (incident): A cannon reloader frozen centimetres from the ammo point, with a live move order that never becomes a use, is not explained by shouldEnablePickup or the load standing point.
- [[setdisabledsynched-leaks-detachments]] (lesson): SetDisabledSynched does NOT remove a machine from Formation._detachments; only UsableMachine.Disable() does and it never runs on the deployment path - a live sibling must prune disabled machines via IsDeactivated
- [[siege-spawner-forward-axis-must-face-away-from-walls]] (lesson): Native RangedSiegeWeapon aim math flips the machine frame 180 degrees, so a custom machine spawner must face away from the walls and its visual body needs a pi rotation.
- [[siege-spawner-scene-requirements]] (howto): A custom siege machine spawner must sit near a siege_deployment_placeholder and have the right upgrade-level visibilities or it is silently unavailable.
- [[campaign-map-siege-slot-picking]] (reference): Campaign-map siege slots are picked by a mouse raycast on the slot's first child collider and drawn as a decal at the slot frame, so a slot off the ground or in water cannot be chosen.
- [[siege-weapon-release-angle-clamp-and-range]] (reference): Ranged siege weapon elevation is clamped by MBMath.ClampAngle around (Top+Bottom)/2, so widening only the Bottom restriction never raises max angle; at a fixed cap range scales with muzzle velocity squared
- [[siegeweapon-forceduse-steals-crew]] (lesson): SiegeWeapon.OnInit sets ForcedUse=true, so vanilla keeps enlisting the NEAREST formation onto your machine and fights your own crewing; fix with SetForcedUse(false) in C# after base.OnInit (prefab variable does not work)
- [[standingpoint-tickaux-toctou]] (lesson): StandingPoint.TickAux checks HasUser once then dereferences UserAgent repeatedly; never call StopUsingGameObject from an OnAgentWieldedItemChange handler (raised from inside TickAux on AutoSheathWeapons points)
- [[weapon-requirement-standingpoint-hasaimovingto-latch]] (lesson): A StandingPointWithWeaponRequirement refuses agents not wielding the projectile, so an agent that loses its ball en route latches HasAIMovingTo permanently and hides the point from everyone else
- [[vanilla-ladder-queue-manager]] (reference): Every SiegeLadder already queues attackers (LadderQueueManager: arcs at the foot, 2 runners, only unscripted men within 30 m crossing the face); don't script the waiting crowd - bar men to their ladder and reshare when a ladder rises
- [[siege-breach-lane-position-invalid-during-deployment]] (lesson): A breach SiegeLane's GetCurrentAttackerPosition is not valid at deployment end; GetNavMeshVec3 on it is a fatal AccessViolation - wait for IsDeploymentFinished, use AsVec2
- [[siege-ladder-geometry-and-throughput]] (lesson): Ladder entity = base 7-11 m out, can sit 7+ m along the wall from MiddleFrame; DefenseWaitFrame can be unreachable for attackers; ~1 climb per 3-4 s per ladder; sending every man at once crushes the foot, a 6-per-ladder feed queue with waiting rows fixed most of it

## ui-gauntlet

- [[banner-editor-shield-texture-nre]] (incident): BannerEditorView.OnNewBannerReadyForShield can throw an intermittent vanilla NRE at character-creation age selection via the thumbnail cache.
- [[custom-screen-over-campaign-map-pitfalls]] (lesson): A mod screen pushed over MapScreen: VerticalBottomToTop reverses lists, TickEvent is dead while paused, the campaign keeps running under it, and TopScreen is MapScreen is true over menus.
- [[gauntlet-atlas-rdc-offline-recompile]] (howto): A Gauntlet atlas .rdc is a 0xA5 header + one DXT5 mip; recompile offline by re-encoding changed BC3 blocks and writing xxh64(png) at rdc 0x60 and its one copy in the _tex.tpac
- [[gauntlet-sprite-atlas-repack-workflow]] (howto): How to add sprites to a Gauntlet atlas tpac: decompose, add PNGs at exact sizes, repack, update SpriteData.
- [[native-tutorial-boxes-need-storymode-to-start]] (lesson): The native tutorial box system (GauntletTutorialSystem) is only started by StoryMode.GauntletUI; in a campaign where the StoryMode submodules do not run, a mod must call OnInitialize itself or no tutorial box ever shows.

## war-sails-naval

- [[navalraid-village-sp-player-needs-raid-levels]] (lesson): A *_navalraid village copy must tag sp_player with land_raid/naval_raid levels, or peaceful visits spawn the player at scene origin (0,0,0), usually in the sea.
- [[seaborne-raid-scene-requirements]] (reference): What a village scene needs for sea-side raids: levels, navmesh faces, landing points, and world-map drop-offs.
- [[seaborne-village-raid-scene-checklist]] (howto): Acceptance checklist for turning a village mission scene into a War Sails seaborne-raid variant, plus the map-side requirement that makes a village sea-accessible at all.
- [[war-sails-sail-cloth-requirements]] (howto): Sail cloth works only when the sail has saved Cloth Editor settings and the mission sail has a banner child; values and shortcuts that were verified.
- [[warsails-main-map-migration-contract]] (reference): What a campaign map needs for War Sails/NavalDLC (v1.2.8): terrain ids, ports, bridges, water plane, caches, blockade and pirate setup.
- [[ws-climber-yaw-convention]] (reference): War Sails rope climbers face local X (yaw 0 starboard / pi port, climb_point at local -x, inboard); using +-pi/2 stands the ropes edge-on to the hull
- [[ws-fmod-sail-sound-hang]] (incident): RESOLVED - War Sails sea-battle FMOD hang is hook_grab one-shot spam (~350/s) when a mod strips NavalDLC's "hook" item, leaving ShipAttachmentMachine._hookItem null; not a vanilla FMOD or sail bug
- [[ws-movement-set-swim-dive-slots-must-be-defined]] (incident): A movement set with swimming/diving action slots = -1 makes the native action lookup read off the table and crash the main tick when an agent enters diving mode.
- [[ws-naval-quirks]] (reference): Smaller War Sails facts: cheat mission needs imperial troops, grappled ships fold sails, sail toggle key, port screen figurehead tooltip NRE, hull XSD warnings.
- [[ws-one-siege-weapon-per-ship]] (lesson): MissionShip supports exactly one ranged siege weapon - InitializeLists keeps the LAST RangedSiegeWeapon found; crewing, ammo, raid-disable and direct control all use it
- [[ws-sail-cloth-params-frozen]] (lesson): FIXED 2026-10-02 - sail cloth meshes keep importer-default cloth params (anchor 1, wind 1, damping 0.95) so the cloth is near-rigid; vanilla square_sail_a uses anchor 0, wind 15, damping 0.2; a fresh FBX import has no cloth settings at all
- [[ws-sail-vertex-paint-pins]] (lesson): Cloth pinning lives in per-vertex colour - alpha 0 pins, blue 0 marks the border ring; sails with only the top pinned fly up like flags in wind. TpacTool prints Color as BGRA
- [[ws-ship-ai-barriers]] (reference): Ships keep AI on deck with a barrier_holder of _barrier_ai_04x04m_nested walls (bo_barrier, ai_limiter, x-centred, rising from origin); hidden only on abandonment; attachment points carry their own connection_barrier that drops while bridged
- [[ws-ship-ballista-prefab-requirements]] (reference): Entity tree a Ballista/ShipBallista needs (navel, body, skeleton, projectile tagged MissileItemID, leaving-position sibling, Pilot, camera, targeting), axis conventions, hardcoded sounds and damage path
- [[ws-ship-deck-stairs-need-collision]] (lesson): A ship navmesh ramp to a raised deck needs physics-only bo_editor_cube treads (unit box, z 0..1) under it or agents fall through or stall
- [[ws-ship-deck-crew-capped-by-spawn-frames]] (lesson): Main-deck crew is min(deck spawn frames, hull main_deck_crew_capacity); a hull value above the prefab's sp_troop_inner/outer_deck count does nothing
- [[ws-ship-editor-authoring-steps]] (howto): Four ship steps exist only as editor buttons: SaveNavMeshFromLocal (a raw navmesh.bin is not the runtime asset), Volume_generator floaters plus EditorShipPhysics, the Cloth Editor save (ShipClothFixer is not a bake), and the SDF water clip
- [[ws-ship-navmesh-boarding-face-rules]] (lesson): NavalDLC ship navmesh boarding ids (NMG9 g3, 1..50) must each be on exactly ONE face with at least one unshared edge, and every attachment machine must sit inside the face with its id; split quads are suspected of a native AV in boarding melee; plus general hand-built ship navmesh conformity rules
- [[ws-ship-rudder-and-burning-prefab]] (reference): ShipControllerMachine prefers a 'controller' child over a tagged rudder, so tiller ships need their own blade driver. ShipBurningSystem needs explicit parent tags, contiguous node indices and BurningSoundNodes
- [[ws-ship-weapon-must-be-shipballista]] (lesson): A ship weapon must be a ShipBallista - other RangedSiegeWeapons do no hull damage (missile not registered), ignore ship velocity, and NRE MissionShip on direct control (ShipBallistaAI cast)
- [[ws-ship-upgrade-slot-mechanism]] (reference): How War Sails turns hull slots into prefab children - upgrade_slot tag + hull tag_id key + slot_prefab_child_id, base/platform, XML load ids, culture and AI upgrade rules

## xml-data

- [[gametext-xslt-runs-before-paired-xml]] (lesson): Each registered resource transforms the accumulated XML before its own XML definitions merge; validators must preserve that order.

- [[same-id-xml-objects-merge-by-xsd]] (lesson): From v1.3, same-id objects in two XML files merge element by element per the XSD (unique keys, AlwaysPreferMerge, `_replaceWhileMerging`); v1.2 appended and the last definition won.
- [[mbproj-xsl-entry-poisons-next-module-merge]] (lesson): A project.mbproj entry naming an .xsl is applied as a transform and merged as XML; the leftover xsl:template nodes crash the next module's merge (KeyNotFoundException in MergeElements) when a game starts, not at launch. Name an empty .xml with the .xsl beside it.

- [[authored-genealogy-cycles-overflow-the-stack]] (incident): A hero listed as his own father in authored XML makes any recursive ancestry walk recurse until a StackOverflow, which .NET cannot catch.
- [[bannerlord-xml-load-abort-semantics]] (reference): MBObjectManager.LoadXml has no try/catch - one bad node silently kills every object after it in the merged document; classic cause of cascading NREs
- [[reused-culture-needs-complete-data]] (lesson): Reusing a vanilla culture id for new content crashes in kingdom init, hero creation and patrol spawning when the culture lacks policies, notable templates or patrol templates.
- [[character-creation-roster-needs-horse]] (lesson): Character creation's age-menu flow dereferences the selected equipment roster's Horse and HorseHarness, so every battle set a culture's character creation can pick needs both
