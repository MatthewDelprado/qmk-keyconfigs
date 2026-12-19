# Matt's Keyboards — QMK Keyconfig Repo

Custom QMK keymaps for Matt's keyboards. Source files live here; the QMK firmware clone used to build them is at `~/Documents/git/GMK`.

---

## Keyboard Directory

| Nickname(s) | Folder | QMK path | MCU | Layout | Notes |
|---|---|---|---|---|---|
| pretty paddy, pretty pad, paddy pad, pizza pad | `pretty-paddy/` | `keyboards/idyllic/pizzapad` | RP2040 (Seeed XIAO) | 3×3 ortho (9 keys) | Sold by MechStock AU. VIA name: "Pizza Pad". |
| dropbear, dropbear 60, db60 solder, hot rod, pink slip (its HHKB case) | `dropbear60/` | `keyboards/kkatano/bakeneko60` | atmega32u4 (atmel-dfu) | 60% tsangan, split BS + RShift | Shows up as "Bakeneko 60" (USB `0x6A6A:0xCBDC`). Home row mods. Builds a `.hex`, not `.uf2`. |
| agar, agar mini | `agar-mini/` | none (ZMK, not QMK) | wireless (BLE), MCU not checked | 40% with arrows, split 3u+3u space | KBDfans "Agar Mini BLE (USB)", USB `0x9D5B:0x2561`. Edited live via ZMK Studio; `agar-mini/tools/` scripts read and write it over serial. Symbols branch since 2026-12-15 (ZMK layers 0 Base, 2 Nav, 3 Symbols, 4 System). See `agar-mini/KEYMAP.md`. |
| corne, corne v4 | `corne-v4/` | foostan's `crkbd` rev4.1 tree, built in `~/Documents/git/vial-qmk` (`corne-v4/firmware/build.sh`) | RP2040 | split 3×6 + 3 thumbs a side | foostan Corne v4.1, Vial, USB `0x4653:0x0004`, 8×7 matrix, 6 layers. Our own build of the factory Vial firmware adds a layer report for the Layer Overlay app. Keymap edited live with `qk-alice/tools` (macro writes need Vial unlocked: hold Tab + Q). See `corne-v4/KEYMAP.md`. |
| neo ergo | `neo-ergo/` | none (Neo Studio firmware, plain VIA) | MCU not checked | Alice, split 2.25u spaces, left column | Neo Studio "NEO ERGO WIRED", USB `0x4E45:0x4552`, 5×15 matrix, 4 layers, layout options 41. VIA definition (not published by Neo) in `neo-ergo/backup/`. Edited live with `qk-alice/tools`. See `neo-ergo/KEYMAP.md`. |
| neo65, neo65 core plus | `neo65/` | none (Neo Studio firmware, plain VIA) | tri-mode (USB, BT, 2.4G), MCU not checked | 65%, one Space, split Backspace | Neo Studio "Neo65 Core Plus", USB `0x36B0:0x30BB`, 6×16 matrix, 4 layers, layout options 9. Only answers VIA over the cable in USB mode (toggle under Caps). PCB sits on pogo pins: reseat it if keys drop out. Edited live with `qk-alice/tools`. See `neo65/KEYMAP.md`. |
| alice, alice duo, qk alice | `qk-alice/` | none (Qwertykeys firmware, plain VIA) | wireless split (two halves + pod), MCU not checked | Alice, split 2.25u spaces, split Backspace, Right Shift + Fn | Qwertykeys "QK ALICE", USB `0x4F57:0x4110`, 5×16 matrix, 4 layers, layout options 11. Not in VIA's list: definition in `qk-alice/backup/`. Edited live over VIA with `qk-alice/tools/` (dump.cjs / apply.cjs, also used for the other VIA boards). Firmware 1.0.6, flashing in `qk-alice/FIRMWARE.md`. See `qk-alice/KEYMAP.md`. |
| ec 60, ec60, cipulot, ec build | `cipulot-ec60/` | `keyboards/cipulot/ec_60` (the board's own firmware wasn't checked) | STM32F401 | 60% tsangan, 7U Space, split Backspace, Right Shift + Fn | Cipulot "EC 60" (electro-capacitive), USB `0x6369:0x6B84`, 5×15 matrix, 4 layers, layout options 172. VIA definition from the-via/keyboards, copy in `cipulot-ec60/backup/`. Edited live with `qk-alice/tools`. See `cipulot-ec60/KEYMAP.md`. |
| waffling60, waffling, waffle | `waffling60/` | `keyboards/4pplet/waffling60/rev_e_ansi`, keymap `matt` in `~/Documents/git/GMK` (branch `feat/waffling60-matt-keymap`) | APM32 (DFU `314b:0106`, dfu-util) | 60% HHKB, split 3u + 1u + 3u space, arrows bottom right | 4pplet "waffling60 Rev E ANSI HS", USB `0x4444:0x0015`, 5×14 matrix, 4 layers, layout options 25, encoder, 17-LED underglow. Our own build (underglow presets per layer). Keymap edited live with `qk-alice/tools`; a reflash resets it to keymap.c. Symbols branch since 2026-12-17. See `waffling60/KEYMAP.md`. |
| kara, rama kara, rama works kara | `rama-kara/` | `keyboards/wilba_tech/rama_works_kara`, keymap `matt` in `~/Documents/git/GMK` | atmega32u4 (atmel-dfu: hold Esc while plugging in) | HHKB 60% | Rama Works "KARA", USB `0x5241:0x4B52`, 5×14 matrix, 4 layers. Our own build (Flow Tap 150, reactive ripple lighting). Keymap edited live with `qk-alice/tools`; a reflash resets the lighting settings. See `rama-kara/KEYMAP.md`. |
| chopper, hibi chopper, wt45, old 40 | `wt45-h1/` | `keyboards/wilba_tech/wt45_h1`, keymap `matt` (our build since 2026-12-19; source in `wt45-h1/qmk/keymaps/matt`, `tools/build_firmware.sh`) | atmega32u4 (atmel-dfu) | 40%, split 2.25u / 1u / 2.75u space, no ; ' / [ ] keys | HIBI Chopper on a wilba.tech WT45-H1 PCB, USB `0x6582:0x0045`, 4×12 matrix, 4 layers, layout options 5. Edited live with `qk-alice/tools`. Symbols branch + mouse since 2026-12-19; System on the key between the Spaces (hold, or tap to lock). Flash: hold Tab while plugging in, dfu-programmer. See `wt45-h1/KEYMAP.md`. |

---

## Repo Structure

Each keyboard gets its own folder:

```
<keyboard-name>/
├── keymap.c       — QMK keymap source
├── config.h       — tap/hold timing overrides
├── rules.mk       — build feature flags
├── KEYMAP.md      — layout reference + Raycast/app setup guide
└── firmware/
    ├── <board>_matt.uf2              — latest built firmware (ready to flash)
    └── <board>_default_RESTORE.uf2  — factory restore backup
```

---

## Build & Flash Workflow

```bash
# 1. Copy keymap into the QMK tree
cp -r <keyboard-folder>/* ~/Documents/git/GMK/keyboards/<qmk-path>/keymaps/matt/

# 2. Compile
qmk compile -kb <qmk-path> -km matt

# 3. Flash (enter bootloader first — see keyboard's KEYMAP.md)
qmk flash -kb <qmk-path> -km matt

# 4. Copy the built .uf2 back here for safekeeping
cp ~/Documents/git/GMK/<board>_matt.uf2 <keyboard-folder>/firmware/
```

After any change: rebuild, test, copy .uf2 back, commit, push.

---

## QMK Agent Instructions

The following are hard-won lessons from building the Pretty Paddy keymap. Apply them to all future keyboard configs.

### 1. LT() only accepts basic keycodes as the tap action

`LT(layer, kc)` — `kc` must be a basic keycode (value ≤ 0xFF). **`HYPR(KC_x)` is a modifier-stacked keycode and will NOT work.** QMK silently strips the modifiers and sends just the bare key — e.g. `LT(layer, HYPR(KC_1))` sends `1`, not `Hyper+1`.

**Fix:** Use an inert placeholder basic keycode inside `LT()` and intercept the tap in `process_record_user()`:

```c
// In layout:
LT(_MY_LAYER, KC_F22)   // KC_F22 is the placeholder

// In process_record_user():
case LT(_MY_LAYER, KC_F22):
    if (record->tap.count && record->event.pressed) {
        tap_code16(HYPR(KC_1));   // send the real output
        return false;
    }
    break;
```

Good placeholder keycodes (basic, safe on macOS, unlikely to trigger anything):
- `KC_F22`, `KC_F23`, `KC_F24` — extended F-keys, macOS ignores
- `KC_SCRL` — scroll lock, macOS ignores
- `KC_PAUSE` — pause key, macOS ignores

Never reuse the same placeholder for two different keys.

### 2. Shared layers for symmetric anchor pairs

When two keys act as mutual chord anchors (hold either one, tap the other), **give them the SAME layer**.

With `HOLD_ON_OTHER_KEY_PRESS`, pressing the second key while the first is held immediately registers the first as held. If the second key is *also* an `LT()` key pointing to a *different* layer, it also registers as held — activating its own layer and preventing it from emitting a keycode.

If both keys share the same layer, the second key's hold attempt is a no-op (layer already active), so it behaves correctly as a chord target.

```c
// CORRECT — K0 and K2 share _TOP_HOLD:
LT(_TOP_HOLD, KC_F22)   // K0
LT(_TOP_HOLD, KC_F23)   // K2

[_TOP_HOLD] = LAYOUT(...,
    KC_F14, KC_TRNS, KC_F14,   // both K0 and K2 positions → same output
    ...
)

// WRONG — separate layers cause K2 to also register as held:
LT(_TOP_LEFT_HOLD,  KC_F22)   // K0 → activates layer 3
LT(_TOP_RIGHT_HOLD, KC_F23)   // K2 → activates layer 4 simultaneously → broken
```

### 3. Hold detection settings (config.h)

For macropad chord layouts (like Pretty Paddy), include both in `config.h` for reliable chord detection. **Do not use these on boards with home row mods** — they turn fast typing rolls into accidental modifiers. For home row mods use `FLOW_TAP_TERM` instead (see `dropbear60/`).

```c
#define HOLD_ON_OTHER_KEY_PRESS   // register hold the instant another key is pressed
#define PERMISSIVE_HOLD           // also register hold if another key completes a full press+release
```

Without these, chords require holding past the tapping term (200ms default) before pressing the chord target — feels sluggish and unreliable.

### 4. Avoid these F-keys on macOS

These conflict with system brightness controls and should never be used as hotkeys:

| F-key | Issue |
|-------|-------|
| F14 | Brightness down |
| F15 | Brightness up |
| F17 | Brightness (some configs / external displays) |

Raycast also does not recognise F21 and above as recordable hotkeys — stay within F13–F20.

**Safe F-key range for Raycast hotkeys:** F13, F16, F18, F19, F20  
(F14, F15, F17 avoided for brightness; F21+ not supported by Raycast)

### 5. When to use HYPR+key vs F-key for chord outputs

Use `HYPR+key` when:
- The binding already exists in Raycast (e.g. user has `Hyper+Return` for full screen)
- No safe F-key is available
- e.g. `HYPR(KC_0)`, `HYPR(KC_ENT)`, `HYPR(KC_BSLS)`

Use F-keys (F13–F20, excluding F14/F15/F17) when:
- Creating new Raycast bindings from scratch
- Cleaner to have a dedicated key with no modifier

### 6. Confirm Raycast can record a keycode before shipping

After building, always manually trigger each chord in Raycast's shortcut recording field to confirm the key is received. Some keycodes (F21+, certain media keys) are silently ignored by Raycast and will never bind. If recording doesn't respond, the keycode is unsupported — pick a different one.

### 7. Build process reminder

```bash
qmk compile -kb <path> -km matt   # always compile before flashing
qmk flash   -kb <path> -km matt   # or drag .uf2 onto RPI-RP2 drive
```

After any keymap change: rebuild → test on hardware → copy `.uf2` back to `firmware/` → commit → push.
