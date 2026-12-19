#!/bin/sh
# Build the Chopper's own firmware: copies qmk/keymaps/matt into the GMK QMK tree and compiles it.
# The .hex lands in firmware/. SKIP_GIT: git status on the GMK tree can take minutes. Flash: hold Tab while plugging in (or press S1 on the back), then
#   dfu-programmer atmega32u4 erase --force && dfu-programmer atmega32u4 flash firmware/<hex> && dfu-programmer atmega32u4 launch
set -e
HERE=$(cd "$(dirname "$0")/.." && pwd)
QMK=${QMK_HOME:-$HOME/Documents/git/GMK}
rm -rf "$QMK/keyboards/wilba_tech/wt45_h1/keymaps/matt"
cp -R "$HERE/qmk/keymaps/matt" "$QMK/keyboards/wilba_tech/wt45_h1/keymaps/matt"
cd "$QMK" && qmk compile -kb wilba_tech/wt45_h1 -km matt -e SKIP_GIT=yes
cp "$QMK/wilba_tech_wt45_h1_matt.hex" "$HERE/firmware/"
