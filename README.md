# ringctl-oss

Open-source control software for the original (2016, "gen 1") Ring Video
Doorbell — the model Ring stopped supporting on **December 31, 2024**. This
project does not depend on Ring's cloud, Ring's app, or any Ring account.

Hardware identified from the unit's label:

| Field | Value |
|---|---|
| Product | Ring Video Doorbell (1st generation) |
| SKU | 8VR1S5-SEN0 |
| FCC ID | 2AEUPBHARG031 |
| Power input | 8-24 VAC, 5Vdc 1A |

## What this is (and isn't)

This generation does **not** run Linux on an application processor the way
later HiSilicon-based Ring doorbells do. It's a small MCU (TI MSP430) paired
with a GainSpan WiFi module. Publicly documented teardown work (exploitee.rs)
found a UART debug shell exposed on the board, prompt `F5->`, with
commands including `ring`, `toggleIR`, `getMotionData`, `setSpeakerVolume`,
`setMicVolume`, `loadFlashImage` (flash the GainSpan WiFi chip) and
`loadMSP430` (flash the MSP430). That shell is this project's primary
integration point — see `docs/protocol.md`.

**Scope, phase 1 (this repo today):** events and control that don't require
reverse-engineering Ring's video pipeline — motion/button events, speaker/mic,
LED ring, general device status — surfaced over MQTT and a small local HTTP
API, so it slots into Home Assistant, Node-RED, or anything else that speaks
MQTT.

**Scope, phase 2 (open, unproven):** independent video capture/streaming.
Nobody has published a complete open video stack for this specific board as
of this writing. It may or may not be practical on this hardware — the camera
path on this generation was built cloud-first, and closed firmware blobs may
block it. Treated here as a research track, not a promise. See
`docs/roadmap.md`.

## Why phase 1 is realistic

The UART shell is undocumented-but-known, not something we have to discover
from zero — see citations in `docs/protocol.md`. Getting to it is a hardware
step (open the case, find the pads, solder a 3.3V TTL UART adapter), not a
software reverse-engineering problem. Everything downstream of "I have a
serial connection" is ordinary software.

## Repo layout

```
docs/            Hardware ID, protocol notes, roadmap, safety notes
hardware/        Photos/notes you add once the case is open
software/ringctl/   Python service: talks to the doorbell over serial,
                    bridges to MQTT, exposes a local HTTP API
software/systemd/   systemd unit to run it as a service on the Pi
```

## Quick start (once you have a serial connection to the board)

```bash
cd software
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ringctl/config.example.yaml ringctl/config.yaml
# edit config.yaml: serial port, MQTT broker, device name
python3 -m ringctl.cli discover --port /dev/ttyUSB0
```

`discover` just opens the port, sends nothing destructive, and logs the raw
shell banner/prompt to a timestamped file under `logs/` — that's the first
real artifact we need from your actual unit, since published command lists
may not match this exact firmware build byte-for-byte.

## Status

No physical UART connection has been made to this specific unit yet. Until
that happens, the serial client is written against the documented command
set but treats every response as unverified and logs everything raw, rather
than assuming the documented behavior is exactly what this board does.

## License

MIT — see `LICENSE`. This project is for interoperating with hardware you
own; it contains no Ring software, firmware, or copyrighted assets.
