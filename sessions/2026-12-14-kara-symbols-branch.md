# Kara on the Symbols branch; Corne and EC 60 checks — 2026-12-14

Tail end of the long "master keymap boards" session (branch `master-keymap-boards`, PR #1). Earlier parts of that
session (the Symbols branch on the Neo Ergo, Corne, Neo65, QK Alice Duo and EC 60) are in the branch's commits.

## What was built
- **Rama Works Kara** moved to the Symbols branch of the master keymap, written live over VIA:
  - `rama-kara/backup/rama-kara-via-backup-2026-12-14.json`: the board before the change.
  - `rama-kara/tools/build_symbols.py`: builds the target from a dump (adapted from the EC 60's script to the Kara's
    5×14 HHKB matrix). Reads the wilba lighting keycodes (0x7E00–0x7E0F) from the dump's old RGB layer.
  - `rama-kara/rama-kara-symbols-target.json` and the readback `backup/rama-kara-via-symbols-2026-12-14.json`
    (0 diffs against the target, macros and layout option unchanged).
  - `rama-kara/KEYMAP.md`, and a Kara row in the `CLAUDE.md` keyboard table.
  - GMK `keyboards/wilba_tech/rama_works_kara/keymaps/matt/keymap.c` updated to the same four layers (Base, Nav,
    Symbols, System) so a future flash matches the board. Compiles: 23,550 / 28,672 bytes, no warnings. Not flashed.
- `.claude/close-out.md`: this repo's close-out config (push policy, docs, overlay-test gate, issues).

## Why
- The user wanted the Kara on the master plan **but keeping its lighting**. Writing over VIA changes only the keymap
  EEPROM block; the Kara keeps lighting settings in a separate block that only a reflash resets. So: VIA write, no flash.
- The old Fn + Space RGB layer had no place in the four-layer master (Base, Nav, Symbols, System), so its lighting keys
  moved onto System, one row down, as on the Neo Ergo. Previewed as a render and approved before writing.
- keymap.c was updated anyway so the source in GMK is not a stale fallback.

## What was retired
- On the Kara: the stock HHKB Fn layer (F-keys, PrtSc/ScrLk/Pause, NKRO toggle on Q), the partial Nav layer, the
  Fn + Space RGB layer, and right ⌥ at bottom right (now ⌃, matching the master). Recoverable from the backup JSON.

## Key decisions
- Fn holds System (MO 3) instead of the old Tri-layer Lower.
- Hyper on G and H, as on every other master board.
- GMK is iCloud-offloaded. Only the folders the Kara build reads were downloaded (parallel `cat` of `dataless` files
  is far faster than `brctl download`). QMK's build runs `git status` for the version string and hangs on the
  offloaded repo, so build with `-e SKIP_GIT=yes`. Recorded in `rama-kara/KEYMAP.md`.

## Other checks this session
- **EC 60:** dumped after it was plugged in; matches `cipulot-ec60/backup/cipulot-ec60-via-symbols-2026-12-09.json`
  with 0 diffs. The master hasn't changed since; the Corne's new Mouse layer can't fit (the EC 60 has 4 layers).
- **Corne flakiness** (halves dropping their link): one bad spell in the morning of 2026-12-12, fixed by a replug.
  30 minutes clean on a new cable, then 30 minutes and 8+ hours clean back on the old cable. Treated as a one-off; no
  reflash. If it recurs: `/usr/bin/log show --last 1h --predicate 'process == "kernel"' --style compact` and look for
  USB errors around the Corne's enumerations (zsh's own `log`
  builtin shadows the system one), and reflash both halves next. The morning's errors had rolled out of the kernel log,
  so the cables couldn't be compared directly.
- **Corne record** updated to the user's hand edits (new Mouse layer), commit 8c82dd1.

## Agar Mini on the Symbols branch (2026-12-15)
- The user asked whether the plugged-in Agar Mini was up to date. A dump showed it still had the 2026-11-23 layout: the
  2026-11-27 target (Hyper G/H, Nav and Fn swapped to ZMK layers 2 and 3, second Space taps Bksp / holds Fn) had never
  been written, and it wasn't on the Symbols branch.
- Built `agar-mini/agar-mini-symbols-target.json` on top of the 11-27 target, rendered it, and wrote it after the user's
  yes (80 keys, saved; readback `backup/agar-mini-zmk-symbols-2026-12-15.json` matches; the board before is
  `backup/agar-mini-zmk-before-symbols-2026-12-15.json`).
- Choices: Fn key holds System (layer 4, left as it was: it is mostly stock firmware keys Studio can't write, and already
  had USB/BT and the media keys). Symbols (layer 3) is the old Fn layer with its symbols and arrows in place; its media
  keys became plain Bksp, Enter, ⇧, ⌘, ⌃. On Nav, the other Space (taps Bksp), the left ⌘, Esc and Enter (tap Enter) hold
  Symbols. Layer 1 is a spare left untouched. Arrows stay on Symbols because the Agar's [ ] placement on R U depends on them.
- Follow-up the same day: the user found Fn "not working" (it held System, which then had only media and USB/BT). The
  master puts the arrows on System, so System got arrows on P L ; . back (the factory layer had them there) and Bluetooth 3
  moved from L to M, over a factory key Studio can't show. Fn stays on System, as on the other boards.
- `tools/gen_print.py` updated for the new layer names; `KEYMAP.html`/`KEYMAP.pdf` regenerated; `KEYMAP.md` rewritten.

## Follow-up
- PR #1 (`master-keymap-boards` → `main`) waits on the user's merge.
- GMK's Kara keymap.c change is on GMK branch `feat/kara-matt-keymap`.

## Agar Mini: Symbols matches the master (2026-12-16)

- The user asked whether the arrows on Symbols were part of the master. They weren't: only the Agar had them, carried over from its old Fn layer, and they had pushed its brackets off S L.
- Rendered and approved, then written with `apply.mjs` (9 keys set, save ok). Readback `agar-mini/backup/agar-mini-zmk-symbols-2026-12-16.json`: 0 mismatches with the target.
  - Symbols: arrows off; [ ] back on S L, $ on R, / on U, - on P, ~ on ; (still on Esc too).
  - Agar extras: ^ on the key after P; / on the full stop, so Shift + Symbols + . types ? (the user asked for the ".?" key back).
- The board's firmware had changed since 2026-12-15: ZMK build 251002 → 261007, which the user said they flashed so it reports layers. The keymap came through; System's hidden factory keys now read as Transparent, and some behaviour names changed. `tools/decode.py` gained `normalize()` mapping the new names to the old, and `gen_print.py` uses it.
- I didn't dump the board before this write, so I can't say which key accounts for the ninth write (8 were planned). The board now matches the target either way.
- The first apply hung: 511 files in `agar-mini/tools/node_modules` were iCloud-offloaded. Fetching them fixed it.
