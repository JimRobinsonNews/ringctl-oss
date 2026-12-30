# Hardware notes for this specific unit

This folder is for the artifacts that only exist once the case is open:
board photos, UART pad labeling, and the first raw capture.

Nothing is here yet — see `docs/hardware.md` for the physical access steps,
then drop in:

- `board-overview.jpg` — top-down photo of the PCB
- `uart-pads.jpg` — close-up of wherever you find the debug pads, with your
  own annotation of which is TX/RX/GND
- `board-revision.txt` — any silkscreen marking near the main shield can
- `first-capture.log` — the first raw serial capture (banner + prompt),
  from `screen -L` / `picocom --logfile` / equivalent, *before* trying any
  commands from docs/protocol.md
