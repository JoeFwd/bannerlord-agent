---
name: truncated-save-source-array-not-long-enough
description: A load that fails with "Source array was not long enough" right after "LoadContext::Load Strings" means the .sav file is truncated; check the deflate stream ends.
type: lesson
topic: saves-serialization
tags: [saves, load-error, corruption, diagnosis]
sources: [TaleWorlds.SaveSystem FileDriver/GameData/LoadContext/ArchiveDeserializer 1.5.7, garrison_crash.sav investigation 2026-12-01]
updated: 2026-12-01
---

# Truncated save: "Source array was not long enough"

If the rgl log shows `LoadContext::Load Strings completed`, then `Source array was not long enough`, then
`Error: Could not load the game!`, the .sav file was cut off while it was written. The in-game popup only says
"A problem occured while trying to load the saved game." No mod code or type definition causes this.

**Why it fails there.** `GameData.Write` writes the strings table last. `GameData.Read` uses
`System.IO.BinaryReader.ReadBytes`, which quietly returns fewer bytes at end of stream. The short strings array
then makes `ArchiveDeserializer.LoadFrom` call `TaleWorlds.Library.BinaryReader.ReadBytes`, and its
`Array.Copy` throws. `LoadContext.Load` catches the exception and prints only `ex.Message`. The
`PerformanceTestBlock` prints "completed" even when the block throws, so a "Resolve Objects block is started"
line never appears.

**How to confirm offline.** The .sav layout is an int32 metadata length, then the metadata JSON, then a raw
deflate stream (`zlib.decompressobj(-15)`). The stream holds the header, the objects, the containers, and the
strings table. A truncated file decompresses with `eof == False`, and the strings table holds fewer bytes than
its int32 length says. In the 2026-12-01 case, 154,175 of 453,070 bytes were missing, which is 2,329 of 10,071
string entries.

**Recovery.** The missing strings cannot be rebuilt, so load an earlier save. One repair was tried: fill the
missing slots with unique placeholders and re-deflate. That gets past the save system. The placeholders that
were game-object StringIds (items, troops, ships) are then logged as `Null object reference found with ID:` and
unregistered by `MBObjectManager.UnregisterNonReadyObjects`. The objects that still point at them crash later.
In the 2026-12-01 case it crashed in `Campaign.OnGameLoaded` → `Clan.AfterLoad` → party strength → morale →
party size → `NavalDLCCampaignShipParametersModel.GetCrewCapacityBonusFactor`, on a ship whose hull or
upgrade-piece id was lost. Each slot would need a real id of the right type, which means knowing each object's
type.

**Resolving rgl crash stacks.** The `#Assembly.pdb@{guid} (n): token:il` lines are MethodDef tokens plus IL
offsets. PowerShell 7 can resolve them in-box with `System.Reflection.Metadata` (`PEReader` →
`GetMetadataReader` → `MetadataTokens.MethodDefinitionHandle(token & 0xFFFFFF)`) against the game and module
`bin\Win64_Shipping_Client` DLLs.

Check free space on the drive that holds `Documents\Mount and Blade II Bannerlord\Game Saves` too. A full disk
is one way to get a truncated save. Check the rgl log of the session
that wrote the save. The game usually crashed or was killed during the save.

Also note: every archive entry length is written as `(short)`. A single saved string over about 32 KB would
corrupt the archive the same way. Rule that out by checking that each entry's short length equals its string
length + 4.

Related: [[saveable-type-definer-ids]] [[vanilla-save-container-definitions]]
