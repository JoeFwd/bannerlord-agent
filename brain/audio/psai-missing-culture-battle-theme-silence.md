---
name: psai-missing-culture-battle-theme-silence
description: A replacement soundtrack that lacks vanilla's culture-specific battle themes (pagan, combat, nord) makes some battles silent, because vanilla still triggers those MusicTheme ids.
type: lesson
topic: audio
tags: [psai, soundtrack, battle-music, silence]
sources: [live Rider evaluation, v1.5.7, dadg_field_04 field battle (2026-11-29)]
updated: 2026-11-29
---

# Missing culture battle themes go silent

`MBMusicManager.BattleMode.GetBattleThemeWithCulture` rolls against `_factionSpecificBattleThemeSelectionFactor`. When the roll succeeds it returns a culture theme instead of `BattleSmall`/`BattleMedium`:

- `sturgia`, `aserai`, `khuzait`, `battania`: `BattlePaganA` (27) or `BattlePaganB` (6), and `_isPaganBattle = true`. Later "turns one side" uses `PaganTurnsPositive/Negative` (40/39), and sieges use `PaganSiege` (38).
- `nord`: `BattleNord` (10246).
- any other culture: `CombatA` (36) or `CombatB` (35).

`MBMusicManager.StartTheme` passes the id straight to `PsaiCore.TriggerMusicTheme`. If the loaded soundtrack has no theme with that id, PSAI stays in `PsaiState.silence` with `effectiveThemeId = -1` for the whole battle, and nothing logs an error. The battle view still reaches `BattleState.Started`.

Rule: a mod that replaces the soundtrack (filters out Native's `soln_soundtrack`) must either define every `MusicTheme` id vanilla can trigger, or remap missing ids to themes it does define before `TriggerMusicTheme`.

Evidence: a DADG field battle (culture `aserai`, 34 vs 130 troops) had `_isPaganBattle = True`, the factor at 0.05 and PSAI silent. The soundtrack defined only themes 1, 5, 7, 9, 10, 12, 13 and 10244, and `PsaiCore.GetThemeInfo(27)` returned null.

Related: [[ws-psai-duplicate-ids-with-native-soundtrack]]
