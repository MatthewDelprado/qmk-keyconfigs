# QK Alice Duo — firmware

Checked 2026-12-07.

## What's on the board

| | |
|---|---|
| Board | Qwertykeys QK Alice Duo (split Alice, two halves + wireless pod) |
| USB | `0x4F57:0x4110`, product "QK ALICE", manufacturer "ALICE" (Qwertykeys' configurator calls this VID:PID "OW ALICE") |
| bcdDevice | `0x0106` → **v1.0.6** (Qwertykeys packs versions as `major<<8 \| minor<<4 \| patch`) |
| USB speed | 2.0 high speed (480 Mbit/s), for the 8 kHz polling |
| Interfaces | 0 keyboard, 1 VIA raw HID (`0xFF60/0x61`), 2 shared (mouse, system, consumer, NKRO) |
| Protocol | VIA protocol 12, 4 layers, 5×16 matrix, layout options 11 |

Read over VIA on 2026-12-07 (read-only; the queries Qwertykeys' configurator uses, see below):

| Part | Version |
|---|---|
| Master (the version VIA reports, `02 04`) | **1.0.6** |
| Host / Left / Right (`08 42 64`) | reply says 3 parts, all **0.0.0** |

So the main firmware is the latest. The sub-versions are no help: the user's own screenshot of cfg.qwertykeys.com
from November (`~/Desktop/Desktop Archive/2026-11/alice_duo_firmware_versions.jpg`) already showed
"Current Version: v1.0.6 (Host: v0.0.0 Left: v0.0.0 Right: v0.0.0)", so this firmware seems not to fill them in.
There is no way to read the halves' versions; whether they took 1.0.6 is unknown.

### Symptom: the pod shows no battery

Per Qwertykeys' user manual, the pod's "L power" / "R power" bars show each half's battery, one bar per 20%, and the
mode light is green for USB (halves on the magnetic cables) and white for 2.4G (halves wireless).
Battery display bugs were fixed in 1.0.1, 1.0.2, 1.0.3 and 1.0.5 (changelog below), and 1.0.4 stopped reporting battery
while wired. Things to rule out before reflashing:

1. **Wired vs wireless.** With the halves on the magnetic cables (green light) the battery level may simply not be
   shown; check with the halves unplugged and the light white.
2. The battery switches under both **Alt** keycaps must be on (without them the halves only run off the cable).
3. **Fn + Space** ("Info", `INF_OUT`, layer 3 row 4 cols 6 and 8 in the Symbols keymap) types out the board's status into a text field; in wireless mode that
   includes the battery level, which tells whether the halves report battery at all.
4. Re-pair: pod to the Mac by USB-C (only the WIN light on), both halves on the magnetic cables until the display
   comes up, then unplug the cables.
5. **Pod indicator brightness.** Configure → Lighting → Pod Lighting → Indicator Brightness (0–20; VIA custom
   channel 27, value 5). It is at **1**; the user can see the pod's other lights at that level, so this is not
   the cause (raised to 10 and put back to 1 on 2026-12-07). Pod underglow brightness (channel 27, value 1) is 10/255.
6. If the bars still stay empty in wireless mode, reflash all four V1.0.6 files (below). **This is what fixed it
   on 2026-12-07.** If it doesn't, ask Qwertykeys support (Support@qwertykeys.com, Discord).

Qwertykeys' user manual: <https://qwertykeys.notion.site/QK-Alice-Duo-User-Manual-1c73d090094280e0befbec71acaf3a8f>

## Latest official firmware

Qwertykeys' firmware page, <https://www.qwertykeys.com/pages/fw>, section "QK Alice Duo":

- **Firmware V1.0.6** — `qk_alice_v1.0.6_….rar` (150,587 bytes) on Qwertykeys' Shopify CDN, uploaded 2025-10-27.
  Four `.uf2` files dated 2025-09-15: `qk_alice_{right,left,master,host}_v1.0.6_20250915.uf2`.
- Qwertykeys' other firmware site, <https://novel.qwertykeys.com/keyboard/QK%20ALICE%20DUO>, also lists 1.0.6 as latest
  (updated 2025-09-25), with the changelog below.
- The user already has it: `~/Downloads/qk_alice_v1.0.6/` (the four `.uf2` files and a must-read note), plus four
  identical copies of the `.rar` in `~/Downloads`. Nothing new to download.
- Must-read note: boards below 1.0.2 have to go to 1.0.2 first (link on pan.quark.cn) to avoid data corruption.
  Not relevant here: the board is on 1.0.6.

### Changelog (from novel.qwertykeys.com)

- **1.0.6**: fixes stuttering keys / missing key output in wireless mode.
- **1.0.5**: firmware can be updated from a Mac from 1.0.5 on; LIGHTING shortcut in the keymap menu; fixes wrong
  battery level display; fixes inconsistent lighting colour changes.
- **1.0.4**: deep sleep by default when the computer sleeps (Configure → FEATURES to turn off); better charging,
  battery level recalibrated after the update; no more (inaccurate) battery percentage from Fn+Space in wired mode.
- **1.0.3**: pod lights now turn off when the computer is off; better battery indicator; gradient effect flicker fixed;
  Caps Lock light no longer tied to pod light brightness.
- **1.0.2**: pod battery indicator fix; repeating macros fix; wireless fixes; indicator brightness setting.
- **1.0.1**: battery indicator fix.

The Alice Duo is **not in mainline QMK** and Qwertykeys publishes no source. Its firmware is closed, built on tabkb's tri-mode
firmware: VIA protocol plus a tabkb file-transfer channel that the configurator uses to flash `.uf2` files over USB.
There is no VIA JSON to load: Qwertykeys' modified VIA, <https://cfg.qwertykeys.com/> (a fork of `tabkb/via-app`), has the
definition built in. Plain usevia.app does not know the board; our `tools/` scripts don't need a definition.
A copy of that built-in definition (VIA v3, from `https://cfg.qwertykeys.com/definitions/v3/1331118352.json`) is in
`backup/qk-alice-duo-via-definition.json`: 5×16 matrix, layout options Split Backspace / Split Left Shift /
Right Shift / 60% Layout, Lighting and Pod Lighting menus, and the custom keycodes (USB Mode, Radio 2.4G, Info, …).

## How Qwertykeys' configurator reads the versions

From `cfg.qwertykeys.com`'s JavaScript, both read-only VIA requests:

- main version: `get_keyboard_value` id 4 → bytes `02 04`, reply bytes 2–5 = 32-bit version
- Host / Left / Right versions: custom-channel get `08 42 64` (channel 66, value 100) → reply byte 3 = count, then 4 bytes per part

## How to update (official procedure, Qwertykeys' Notion guide)

Guide: <https://qwertykeys.notion.site/QK-Alice-Duo-Firmware-Upgrade-Guide-1ce3d0900942803fbdafd654f5b3aca0>

Not like the Neo65: no bootloader key, no mass-storage volume, no QMK Toolbox. The board flashes itself from the web configurator
while running. From v1.0.5 on it can be done from a Mac; older firmware needed Windows.

1. Back up the keymap first: `cd qk-alice/tools && node dump.cjs ../backup/qk-alice-via-before-firmware-<date>.json`.
2. Close anything else that talks to the board (VIA, our scripts, the layer overlay app).
3. Use the **original Qwertykeys cable**, plugged straight into the Mac (no hub, no coiled aviator cable: Qwertykeys warns
   that these can corrupt the flash and leave the board stuck mid-flash).
4. Plug the wireless pod into the Mac and attach both halves to the pod with the magnetic cables.
5. In Chrome or Edge (not Firefox, not Safari), open <https://cfg.qwertykeys.com/>, authorise the keyboard, go to
   **Configure → Firmware**.
6. Files: `~/Downloads/qk_alice_v1.0.6/`. Flash the four files one at a time, in this order. For each: **Open** → pick the file → check the version shown is
   newer than the board's → **Flash** → in the browser's device popup pick the board → **Connect** → wait for 100%
   and the automatic reboot.
   1. Right — then unplug the right half's magnetic cable
   2. Left — then unplug the left half's magnetic cable
   3. Master
   4. Host
7. Reconnect both halves, then check the keymap: `node dump.cjs` to a new file and compare with the backup; if it was
   reset, `node apply.cjs <backup>` puts it back (it writes only differing keys and reads each back).

Do not unplug the USB cable or power anything off during a flash.

## Risks

- A failed or interrupted flash can leave a half or the pod stuck; recovery would need Qwertykeys support (no published
  bootloader or recovery procedure).
- A firmware update may reset the keymap, macros and layout options stored in EEPROM. Keep a `dump.cjs` backup.
- Flashing older firmware over newer, or files in the wrong order, is untested by us.

## Log

- 2026-12-07: checked, Master on V1.0.6 (latest); Host/Left/Right report 0.0.0, as in the user's November screenshot. Saved the VIA definition. Nothing flashed.
  Pod indicator brightness is 1/20; raised to 10, then put back to 1 (the other pod lights were visible, only the
  battery bars and mode light were missing). Today's Symbols keymap first dropped the two `Info` keys (0x7E0D)
  that the old keymap had; the main session put them back on Fn (System, layer 3) + either spacebar. `Info leds` (0x7E0C, "toggle display current KBD to LED") is not on
  any key, old or new.
  Tested `Info leds` (0x7E0C) on the base-layer \ key, halves wireless: no change on the pod. Put \ back; a dump
  matches `qk-alice-symbols-target.json` exactly.
  Fn + Space (Info) typed nothing with the halves wireless; the key is on the board (layer 3, row 4, cols 6 and 8),
  reached by holding MO(3), the Fn right of Right Shift.
- 2026-12-07, reflash: the user approved reinstalling all four V1.0.6 files to try to fix the battery display.
  - Backup first: `backup/qk-alice-via-before-firmware-2026-12-07.json` (identical to `qk-alice-symbols-target.json`).
  - Files copied to `firmware/` (sha256 as in `~/Downloads/qk_alice_v1.0.6/`); all valid UF2, family IDs
    0x4F574110 master, …11 host, …12 left, …13 right.
  - Flashed from Chrome at cfg.qwertykeys.com, Configure → Firmware, in order right, left, master, host, unplugging each
    half's magnetic cable after its flash. Right and host showed "Flash successful"; left and master rebooted
    straight after their transfer (the success signal per the guide). The host flash needed Chrome's device popup
    (Connect), and its first attempt did nothing; the second went through. After the master reboot the Firmware
    item stopped responding to clicks until the page was reloaded.
  - The master flash reset the keymap to Qwertykeys' default, layout options to 0 and cleared all macros. Lighting
    settings, NKRO and debounce kept their values.
  - Restored with `node apply.cjs ../qk-alice-symbols-target.json` (160 keys + macros) and layout options 11 via
    `03 02 00 00 00 0b`. Readback `backup/qk-alice-via-restored-after-firmware-2026-12-07.json` matches the pre-flash
    backup exactly (keymap, macros, layout options).
  - After: main firmware 1.0.6, bcdDevice 0x0106, Host/Left/Right still report 0.0.0.
  - Result: with the halves wireless, the pod shows the L/R battery bars again. Reflashing all four parts fixed it, so
    the halves (or host) were most likely missing an earlier battery-display fix even though the master read 1.0.6.
    The Host/Left/Right versions read 0.0.0 both before and after, so they can't tell you whether a part is out of date.
