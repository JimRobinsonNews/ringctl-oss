# Hardware identification and physical access

## Confirmed identity

From the label photographed on this unit:

- Product name: Ring
- Model name: Video Doorbell
- FCC ID: 2AEUPBHARG031
- SKU: 8VR1S5-SEN0
- Power input: 8-24 VAC, 5Vdc 1A
- MAC ID present (WiFi radio)

This is the original (2016) Ring Video Doorbell, "gen 1." Ring's own
device-support page lists this model's software/security updates as ended
**December 31, 2024**.

## What you need before opening the case

- Phillips/Torx bit set (Ring uses small security screws on some revisions)
- A 3.3V TTL USB-to-serial adapter (FTDI FT232RL board, or a CP2102 board —
  either is fine, both are ~$8-12). **Do not use a 5V adapter** — this board's
  logic level is 3.3V and 5V on the RX/TX lines can damage it.
- A fine-tip soldering iron and thin wire (30 AWG wire-wrap wire works well)
  if the UART pads are unpopulated through-holes rather than a pin header
- A multimeter (continuity mode) to confirm which pad is TX, RX, and GND
  before connecting anything live
- Isopropyl alcohol + a toothbrush — these units are usually filthy inside
  after years outdoors (yours clearly has been — note the dust/grime on the
  label and housing in the reference photo)

## Finding the UART pads

Public teardown documentation (exploitee.rs wiki, "Ring Doorbell") includes
pinout photos of the debug header on this board generation. Pad location can
vary slightly between PCB revisions even within "gen 1," so treat that
pinout as a strong starting hypothesis, not gospel for this exact unit:

1. Open the case (the 2 screws visible on the back, under the mounting
   bracket slots).
2. Look for a row of 4-6 unpopulated through-holes or a small header, usually
   near the main SoC/shield can, labeled or unlabeled.
3. Before connecting anything: use the multimeter to confirm GND against the
   board's shield/battery negative, and distinguish TX from RX by checking
   which pad shows voltage toggling during power-on (that one is a TX from
   the board's perspective — never drive it from your adapter).
4. Wire your adapter's GND to board GND, your adapter's RX to the board's TX
   pad, and your adapter's TX to the board's RX pad (cross them, as always
   with UART).
5. Power the doorbell (USB cable it ships with, or bench supply within
   8-24VAC / 5Vdc spec — do not improvise voltage here) and open a serial
   terminal at common Ring-era baud rates: try 115200 first, then 9600,
   57600, 38400 if you see garbage.
6. Per public documentation, pressing a key after connecting should surface
   an `F5->` prompt.

## Safety notes

- The hardwire terminals on this unit carry low-voltage AC (8-24VAC), not
  mains — still, don't work on it while it's wired into your existing
  doorbell transformer circuit. Power it over USB/battery for all of this
  work.
- Blow away eFuse/debug-lockout concerns don't really apply to this
  generation the way they do to newer HiSilicon Ring cameras — this is the
  simpler, older MSP430 + GainSpan design, which is part of why a shell is
  known to be exposed at all on this hardware.
- Once you have a terminal session, capture *everything* to a log file
  (`screen -L`, `picocom --logfile`, or similar) before trying any command.
  That transcript is the single most valuable artifact for this project —
  more valuable than guessing from published command lists.

## Open items for you to fill in once the case is open

Add photos/notes here as you go:

- [ ] Board revision marking (silkscreen near the main shield can)
- [ ] Photo of the UART header/pads with your own pin labeling
- [ ] Confirmed baud rate
- [ ] First raw capture of the shell banner (paste into `hardware/first-capture.log`)
