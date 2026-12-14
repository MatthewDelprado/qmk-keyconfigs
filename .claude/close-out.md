# close-out config — matt-keyboards

## Git
- Push policy: commit and push straight to `main`. Exception: while a session is working on a branch with an open PR (e.g. `master-keymap-boards`, PR #1), commit to that branch and push it, so the work rides the PR; it reaches `main` when the user merges.
- Firmware source lives in a separate repo, `~/Documents/git/GMK` (QMK fork, remote `MatthewDelprado/qmk_firmware`). Commit a board's `keymaps/matt` changes there on that board's branch, by path. GMK is iCloud-offloaded: a bare `git status` can hang, so scope it to the keymap path (`git status -- <path>`) and time-limit it.

## Docs
| File | Check |
|---|---|
| `<board>/KEYMAP.md` for every board the session touched | Layers, backups, restore command and how to rebuild match what is on the board now |
| `CLAUDE.md` keyboard table | One row per board, with folder, QMK path, MCU/bootloader, layout and USB ids current |

## Gates
### Overlay tests
- **When:** the session changed anything under `layer-overlay/`
- **On fail:** stop
- `layer-overlay/app/test.sh`

## Issues
- Repo: `MatthewDelprado/qmk-keyconfigs`. GitHub's default labels only; no in-progress label (claim with a comment).
- Close issues this session resolved, with a note. File an issue for any leftover work, each self-contained.
