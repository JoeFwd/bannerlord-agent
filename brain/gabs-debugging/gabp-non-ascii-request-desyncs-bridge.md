---
name: gabp-non-ascii-request-desyncs-bridge
description: A GABS call whose JSON holds a non-ASCII character (e.g. a hero name with "é") stalls the GABP bridge for good; the game keeps running. Lib.GAB compares a byte Content-Length with a decoded string length.
type: lesson
topic: gabs-debugging
tags: [gabs, gabp, lib-gab, utf8, hang, framing]
sources: [DADG release playtests 2026-12-26 (reltalk, heroname cdb captures), Lib.GAB Transport/TcpTransport.cs ProcessMessagesAsync]
updated: 2026-12-26
---

Any request carrying a multi-byte UTF-8 character, such as `hero/get_hero {"nameOrId":"Pierre de Brézé"}`, never gets an answer, and neither does any later call on that connection (ping included). The game is NOT frozen: its main thread keeps ticking the map, and the TCP link stays Established.

Cause: `Lib.GAB` `TcpTransport` decodes each read into a `StringBuilder`, then checks `content.Length < messageStart + contentLength`. Content-Length counts UTF-8 bytes, but `content.Length` counts UTF-16 chars, so a body with "é" always looks one char short and waits forever. Later requests are appended behind it, so the buffer stays desynced. (Decoding per read chunk can also split a multi-byte char.) The fix belongs in Lib.GAB: buffer bytes and slice the body by byte count.

How to apply: until Lib.GAB is fixed, pass string ids (`hero/get_player`, settlement or clan tools give ids) instead of accented display names, and treat a GABS-wide timeout right after a non-ASCII argument as this bug, not a game hang. Check with a stack sample (main thread in normal `MapState.OnTick`) before blaming the mod.

Related: [[gabp-bridge-stall-while-game-runs]], [[hung-game-sampling-with-cdb]]
