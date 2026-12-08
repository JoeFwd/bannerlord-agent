---
name: harmony-prefix-hidden-by-jit-inlining
description: A Harmony prefix on a small method can never run in a Release game because the JIT inlined it into an already-patched caller; under a debugger the JIT does not inline, so the fix "verifies" fine. Patch a method too big to inline and verify without a debugger
type: lesson
topic: harmony-patching
tags: [harmony, jit, inlining, debugger, verification, release]
sources: [PrivateWars a7a2729 "close the battle scope at FinalizeEventAux", MapEventUpdatePrivateWarScopePatch.cs:71-81]
updated: 2026-12-06
---

# A Harmony prefix can be inlined away

Harmony replaces a method with a newly compiled copy. If that copy calls a small method you patch afterwards, the JIT
may already have inlined the small method into it. The call never goes through the patched body, so your prefix never
runs. A short private method (a 15-byte `MapEvent.FinishBattle`) inside a patched big method (`MapEvent.Update`) is the
typical case.

With a debugger attached (a Rider debug session), the JIT does not optimise, so it does not inline. The prefix runs and
the fix looks verified. Players on a normal launch keep the bug, and staff who test under Rider "cannot reproduce" it.

Rules:
- Prefer a target that is too large to inline, or the single choke point every path goes through.
- Verify a Harmony fix on a launch with no debugger attached (launcher or plain GABS start, Release DLLs). A pass under
  a debugger does not prove it.
- If a prefix must sit on a tiny method, check that it fires in a Release run (a log line or counter).

Example: [[dadg-private-war-capture-garrison-eviction]] (the dadg-agent brain). The 2026-10-27 `FinishBattle` prefix fix
passed only under a debugger. The real fix prefixes the private `FinalizeEventAux`.

Related: [[harmony-patch-failure-kills-game-silently]], [[rider-eval-pause-looks-like-hang]]
