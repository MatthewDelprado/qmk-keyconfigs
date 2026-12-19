ENCODER_MAP_ENABLE = yes
VIA_ENABLE = yes
MOUSEKEY_ENABLE = yes

# Hickey (layer overlay): report the active layer on the QMK console, since VIA hides the matrix
CONSOLE_ENABLE = yes
SRC += layer_report.c

# Regenerate underglow_presets.h from underglow.json on every build
UNDERGLOW_GEN_ERROR := $(shell python3 $(KEYMAP_PATH)/gen_underglow.py)
ifneq ($(UNDERGLOW_GEN_ERROR),)
    $(error $(UNDERGLOW_GEN_ERROR))
endif
