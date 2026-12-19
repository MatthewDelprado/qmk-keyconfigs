# Mouse layer rollout, HIBI Chopper, Master Keymap page redesign — 2026-12-19

Covers 2026-12-17 to 2026-12-19 (work not committed since 08d12f0).

## What was built

### Master mouse layer on more boards (MOUSE.md)
- **Corne v4** (2026-12-17, over Vial): the master mouse layer. `corne-v4/tools/build_mouse.py`,
  `corne-v4-mouse-target.json`, backups before/after, `PROPOSAL-mouse.png`, KEYMAP.md section. Speeds are still
  hold-only: tap-to-set needs firmware 39c66cc on both halves (that commit was reverted on main, 4c844d4, until it's flashed).
- **Waffling60** (flashed 2026-12-17, Symbols branch + mouse layer with tap-to-set speeds). `waffling60/` holds the
  records: KEYMAP.md, backups, target, tools and a copy of the QMK keymap (the source lives in GMK on
  `feat/waffling60-matt-keymap`). On 2026-12-18 the board was found changed by hand (Right Shift, bottom-right keys,
  the key between the Spaces is KC_NO); dump in `backup/waffling60-via-2026-12-18-found.json`, written up at the end
  of KEYMAP.md. keymap.c still has the old keys, so a reflash undoes them.
- **Cipulot EC 60** (2026-12-18, over VIA): the mouse layer on System; Space left-clicks (the user's idea, now a
  MOUSE.md rule for one-Space boards). `cipulot-ec60/tools/build_mouse.py`, target, backups, picture, KEYMAP.md section.

### HIBI Chopper (wilba WT45-H1), new folder `wt45-h1/`
- An old 40% back in use. Symbols branch + mouse written over VIA, with a commentable artifact
  (https://claude.ai/artifact/Txd12aRppn9zpvgmpzBPtG, made by `tools/gen_page.py`). The user's comment kept the
  bottom-right key as Control; System went on the 1u key between the Spaces.
- Same day: **our own QMK firmware** (`wt45-h1/qmk/keymaps/matt`, `tools/build_firmware.sh`, hex in `firmware/`).
  `SYS_TT` on the middle key: hold for System, tap to lock it on, tap again to unlock. `SPD_1K/2K/4K` on U I O: tap to
  set or hold. Keymap generated from the VIA readback by `tools/via_to_qmk.py`. Flashed, readback 0 mismatches,
  macro (⇧⌃⌘S) written back.

### Master Keymap page, layout C (`master-page/`)
- The artifact https://claude.ai/artifact/H2vvKgg1Ms7CHMRoAPFRFc rebuilt from scratch: a sidebar of boards with
  status dots (Symbols, mouse, open), a page per board (status cards, how it differs, master changes since it was
  last changed, its layers), a master page with the status table, rules, change history and open questions.
- `build.py` takes the live page's state, adds `fleet.json` (board status, change history) and draws the EC 60,
  Chopper, QK Alice and Waffling60 straight from their VIA readbacks (`boards.py`). `shell.css` and `main.js` are the
  page; its Edit mode still saves itself. README explains the update loop.

## Why
- **Chopper firmware instead of a VIA lock key:** the user wanted one key that holds *and* tap-toggles. QMK's TT()
  does that but needs TAPPING_TOGGLE taps, 5 on the stock build, which VIA can't change. A custom keycode was
  simpler and exact than TT with TAPPING_TOGGLE 1, whose behaviour I couldn't trace with confidence.
- **Keymap source in matt-keyboards, built into a GMK copy:** keeps the board's record and source in one folder; the
  build script copies it into GMK, so GMK's `keymaps/matt` for the Chopper is a build copy (not committed there).
- **Matrix-order keymap (no LAYOUT macro):** the VIA readback is in matrix order, so the layers map one to one and
  can be regenerated without hand-matching a layout.
- **Page redesign (layout C picked from rendered A/B/C):** the page's jobs had become "what's on each board and what
  is it missing", which a per-board page answers. Layers are stacked with a jump row rather than tabs, so comments
  and export reach every key.
- **Boards drawn from readbacks:** a hand-drawn board drifts; a readback shows what's really there (it caught the
  Waffling60's hand edits).

## What was retired
- The Chopper's stock wilba firmware (back to it: build `wilba_tech/wt45_h1:via` from the-via/qmk_userspace_via).
- The Master Keymap page's tab layout and its hand-made `waffling60` board drawing (replaced by the readback one).

## Key decisions
- On one-Space boards the Space bar left-clicks on the mouse layer (MOUSE.md, 2026-12-18).
- The Chopper's middle key no longer taps Enter (it locks System); Enter stays on the home row.
- `build.py` writes page content only: the artifact tool adds the page skeleton, and a full document got nested.
- QMK builds on GMK use `SKIP_GIT=yes`: `git status` on the iCloud-offloaded GMK tree took minutes under load.

## Follow-up
- Waffling60: match the bottom-right keys to the keycaps, give the middle key a job, fix the dead key right of =,
  then bring keymap.c in GMK up to date (start from the other session's version with layer reports and underglow).
- Corne: flash 39c66cc to both halves for tap-to-set speeds, re-apply the target.
- Kara: where its mouse layer goes (System's lighting keys sit on the mouse spots).
- Neo Ergo, QK Alice, Neo65: no mouse layer yet. Dropbear60: still the old single Fn layer.
- The Chopper has no lights, so a locked System is invisible; the layer overlay could show it if the firmware sent
  layer reports (12 KB free).
