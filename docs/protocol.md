# UART shell — documented command set (unverified against this unit)

Source: exploitee.rs wiki, "Ring Doorbell" page, hardware teardown section.
This is third-party public reverse-engineering of this board generation, not
official Ring documentation, and it predates this specific unit by years.
Treat every entry below as a hypothesis until confirmed against a real
transcript from `hardware/first-capture.log`.

Prompt observed: `F5->` after connecting and pressing a key.

| Command | Documented meaning |
|---|---|
| `toggleIR` | Toggle IR LEDs |
| `ovOn` / `ovOff` | Overlay/overclock (unclear — treat as unknown until tested) on/off |
| `ovResetHigh` / `ovResetLow` | Related to the above, reset line control |
| `bootOv` | Boot the overlay/secondary processor path |
| `resetMsp` | Reset the MSP430 |
| `callMeMaybe` | Unknown — name suggests a call/notification test hook |
| `gotoStandby` | Put camera in standby mode |
| `buildNumber` | Get firmware build number |
| `loadFlashImage` | Load image to GainSpan WiFi module's flash |
| `loadMSP430` | Load a binary to the MSP430 |
| `getPot` | Read a potentiometer/ADC value (likely light sensor or similar) |
| `ring` | Trigger the doorbell ring event |
| `setSpeakerVolume` | Set speaker volume |
| `setMicVolume` | Set microphone volume |
| `getMotionData` | Read motion sensor data |

Known-unknown: exact argument syntax for each command, return format, and
whether any of these are gated behind an auth step on this firmware build.
The original source showed usage inline with the shell session; this table
is the command *names* extracted from that session, not a verified API spec.

## What `ringctl` does with this

The serial client (`software/ringctl/serial_client.py`) is deliberately not
hardcoded to assume response formats. It:

1. Opens the port, sends a newline, and waits for a prompt match (`F5->` by
   default, configurable).
2. Sends a command, and captures everything received until either a timeout
   or the next prompt — raw, unparsed, timestamped — to a log file.
3. Optionally hands the raw text to a per-command parser if one has been
   written for that command (starts empty; add parsers in
   `software/ringctl/parsers.py` as you confirm formats against your unit).
4. Publishes parsed events to MQTT when a parser exists; always publishes
   the raw text to a `.../raw` topic regardless, so nothing is silently
   dropped while parsers are still being written.

This means day one usage is: connect, run `discover`, get the real banner
and confirm the prompt and baud rate, then run `probe <command>` for each
documented command one at a time, read what comes back, and we write the
real parser against your unit's actual output — not the other way around.

## Open questions this project does NOT have answers to yet

- Is there authentication in front of this shell on later production builds
  (your unit, 2016-era, is an early build — may be fully open)?
- Does `loadFlashImage` / `loadMSP430` require a signed image, and if so, is
  signature verification enforced by the MSP430 bootloader or only by Ring's
  own flashing tool? (This matters a lot for "new firmware" as a goal —
  if verification is enforced in boot ROM/hardware, replacing firmware on
  the MSP430 itself may not be possible without a hardware exploit; replacing
  behavior at the shell/control layer, which is this project's actual scope,
  does not depend on this at all.)
- Video path: is there any local frame access through this shell, or is video
  exclusively handled by the GainSpan module talking directly to Ring's
  cloud, with the MSP430 shell having no visibility into it? Unknown until
  someone checks `getMotionData`/`ring` behavior and watches for any related
  commands not yet documented publicly.
