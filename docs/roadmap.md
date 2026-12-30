# Roadmap

## Phase 0 — Hardware access (you, physical, not yet done)
- Open case, locate UART pads, confirm with multimeter, solder adapter
- Get a raw, logged shell session (`hardware/first-capture.log`)
- Confirm baud rate and exact prompt string

**Exit criteria:** a real transcript committed to the repo.

## Phase 1 — Control app (this repo's main scope)
- `ringctl` service connects over serial, keeps the shell session alive
- Probe each documented command against your real unit, write parsers as
  formats are confirmed (`software/ringctl/parsers.py`)
- MQTT bridge: `ring`, `motion`, `build_number`, `speaker_volume`,
  `mic_volume` as topics; raw passthrough topic for anything unparsed
- Minimal local HTTP API for manual testing without an MQTT broker
- systemd unit so it runs persistently on the Pi (GAServer)
- Home Assistant MQTT discovery config (optional, once topics are stable)

**Exit criteria:** doorbell button press shows up as an MQTT event within a
second or two, with no Ring account or cloud involved.

## Phase 2 — Video (open research, not committed)
- Determine whether any frame/image data is reachable from the MSP430 shell
  at all, or whether video is exclusively a GainSpan-to-cloud path invisible
  to this shell
- If invisible: options are (a) accept no local video on this generation and
  treat the doorbell purely as a smart button/motion sensor, paired with a
  separate cheap IP camera if video matters to you, or (b) a much deeper
  effort — pulling and analyzing the GainSpan module's firmware and Ring's
  original app/cloud protocol, which is a different and larger project
- Document findings either way in `docs/protocol.md`, so the repo is honest
  about what this hardware generation can and can't do, rather than
  overselling a "new firmware" headline

## Non-goals
- Re-implementing Ring's cloud service
- Anything that requires a Ring account, Ring servers, or redistributing
  Ring's own binaries/firmware
