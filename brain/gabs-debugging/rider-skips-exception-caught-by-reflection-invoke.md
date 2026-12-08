---
name: rider-skips-exception-caught-by-reflection-invoke
description: Rider does not stop on an NRE thrown from a Gauntlet UI command (or any method called through reflection); its catch-handler lookup fails with CORDBG_E_CODE_NOT_AVAILABLE, it auto-resumes, and the game dies. Check idea.log, and break with a line breakpoint instead.
type: lesson
topic: gabs-debugging
tags: [rider, debugger, clr, exception-breakpoint, gauntlet, reflection, crash]
sources: [DADG lead-assault crash 2026-12-07, Rider 2026.2.4 idea.log]
updated: 2026-12-07
---

# Rider skips exceptions caught by a reflection invoke

Rider can be attached with `NullReferenceException` in its CLR exception breakpoints and still let the game crash without pausing. This happens when the exception is thrown inside a method that the game called **through reflection**. Every Gauntlet button command takes that path: `GauntletView.OnCommand` → `ViewModel.ExecuteCommand` → `Common.InvokeWithLog` → `MethodInfo.Invoke`. That covers game-menu options, so menu `on_consequence` and `on_init` code runs under it.

Rider receives the exception event. It then asks for the frame of the catch handler, so it can decide whether the exception is "handled in user code". Here that handler is the native reflection boundary, which wraps the exception in a `TargetInvocationException`. The lookup fails, and Rider resumes the process instead of stopping. `InvokeWithLog` logs the exception and rethrows it. It escapes into the native engine tick, and the game exits.

Evidence is in `%LOCALAPPDATA%\JetBrains\Rider<ver>\log\idea.log`, logged at the crash time:

```
SEVERE - DebuggerWorkerProcessHandlerBase - Exception in debugger process: Failed to execute OnException2.
Resume process Could not get function from a frame. The code is currently unavailable. (0x80131309)
  at ICorDebugFrameEx.GetFunction
  at CorExceptionEventsProcessor.GetArgsForHandledException(... handlerFrame ...)
```

The game side still writes the full managed stack to `rgl_log_errors_<pid>.txt`. It starts with `Exception occurred inside invoke: ExecuteAction` and contains `Unhandled Exception: System.Reflection.TargetInvocationException ---> System.NullReferenceException`.

**How to apply:**
- If Rider "did not catch" a crash, grep idea.log for `0x80131309` near the crash time before you suspect the exception settings.
- Read the stack from `rgl_log_errors_<pid>.txt`.
- To stop on the crash, set a line breakpoint (decompiled source works) on the method at the top of that stack, or on its caller, and reproduce. Exception breakpoints will not fire on this path.

Related: [[clr-exception-breakpoints-needed-to-catch-silent-death]], [[dead-game-looks-like-unhit-breakpoint]], [[resuming-from-first-chance-exception-kills-process]]
