"""Configuration of the alien MRI localizer (2026-10-13). Every duration, key and path lives here.

Design-level timing (ITIs, which trials carry a probe, probe content) comes from the design CSV
(generate_localizer_designs.py); the values below are the presentation side and must match the
probe columns of the design (probe_max_rt, probe_total), which run_localizer.py checks.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
DESIGN_DIR = HERE / "designs"
STIM_DIR = HERE / "stimuli"
# the video version (2026-10-23): per class its frames for the scanner, still images for the probes
MANIFEST = STIM_DIR / "localizer_manifest_video.json"
DATA_DIR = HERE / "data"
FEEDBACK_IMAGES = {"correct": STIM_DIR / "feedback" / "feedback_correct.png",
                   "incorrect": STIM_DIR / "feedback" / "feedback_false.png"}

# ---------------------------------------------------------------------------
# Timing (seconds)
# ---------------------------------------------------------------------------
T_STIM = 1.0                # each video, in full (24 frames at 24 fps; 0.75 s pictures before 2026-10-23)
PROBE_MAX_RT = 1.5          # answer window, as the old study actually ran (maxWait=1.5)
PROBE_TOTAL = 2.0           # probe plus feedback, measured from probe onset (old: core.wait(2 - RT))
TIMEOUT_MAX = 5.0           # timeout message: until a button or this long (old timeout_message)
T_BLOCK_LEAD_IN = 5.0       # fixation after the trigger, before the first trial
T_BLOCK_LEAD_OUT = 5.0      # fixation after the last trial of a block
FINAL_FIXATION = 7.0        # fixation after the last block, before the goodbye screen (old: 7 s)
DRY_RUN_SCALE = 0.02        # --dry-run multiplies every duration by this

# ---------------------------------------------------------------------------
# Keys
# ---------------------------------------------------------------------------
# Scanner button box as in the old RepChanges study (config_shared.py): b = blue, right index;
# z = yellow, right middle; r = red, left index; g = green (unused; colors per the user 2026-11-09). J/K/L also work,
# for a laptop. THE ONE PLACE TO CHANGE THE RESPONSE KEYS.
# Settled 2026-11-04 from RepChanges on the same scanner (config_shared.py:35-38, its button
# check in instruction_texts_shared.py:4-7, loc_1_utils.py:119-133): every session's check passed
# on b, z, r and g in turn, so these are four different buttons and the box sends z, not y. The
# button colors (user, 2026-11-09): b blue, z yellow, r red, g green. g was never an answer in
# RepChanges, so it does not mean "neither"; it only advances screens. "y"
# stays as a layout fallback only (the one key a German layout swaps; no other button sends it).
# 2026-11-05: the main task's MRI answers now follow this same pattern (b left, z right, r the
# third answer, there the middle picture), so a button means the same in both MRI tasks.
# 2026-11-26 (user): the two index fingers choose the pictures, each on its own side, and the
# right middle finger says neither: r (red, left index) = left picture, b (blue, right index) =
# right picture, z (yellow, right middle) = neither. Before: b left, z right, r neither. The main
# task changed the same day (r left, b middle, z right).
KEY_LEFT = ("r", "j")            # left picture: red, left index
KEY_RIGHT = ("b", "k")           # right picture: blue, right index
KEY_NEITHER = ("z", "y", "l")    # neither picture: yellow, right middle
KEY_CONTINUE = ("b", "z", "y", "r", "g", "space")   # participant-paced screens (any button, as RepChanges)
# after this block the anatomical scan and the field maps (2026-11-17): a screen that only the
# experimenter's space ends, so the scanner's pulses during those scans cannot start anything
SCAN_PAUSE_AFTER_BLOCK = 3
KEY_OPERATOR = ("space",)   # operator screens before each block (keyboard only)
TRIGGER_KEYS = ("t", "T")   # the scanner's trigger (either case, as the old setup); the first one of a block is its t0
KEY_QUIT = ("escape",)
# button check before block 1: (instruction string key, accepted keys) in order
BUTTON_CHECK = (("check_left", KEY_LEFT), ("check_right", KEY_RIGHT),
                ("check_neither", KEY_NEITHER))

KEYBOARD_BACKEND = "ptb"    # 'ptb' (best timing) or 'event' (no macOS permission needed)

# ---------------------------------------------------------------------------
# Display (mirrors the main task: black background, height units)
# ---------------------------------------------------------------------------
FULLSCREEN = True
SCREEN = 0
BACKGROUND_COLOR = (0.00392, 0.00392, 0.00392)   # exactly RGB 128, the frames' background, as the main task (2026-11-09; (0, 0, 0) is 127.5 and can render as 127; black before 2026-10-23)
WINDOW_SIZE = (1280, 720)   # only when not fullscreen
UNITS = "height"

STIM_HEIGHT = 0.60          # a video: its central square (the full 1080-line frame height); 0.60 since 2026-10-26
                            # (0.50 before), as the main task, so the objects are as large as on the old cards
PROBE_HEIGHT = 0.60         # each probe square, as tall as the video square: an item has one size (2026-10-23; 0.60 since 2026-10-26)
PROBE_X = 0.40              # probe square centers at -x and +x
FEEDBACK_HEIGHT = 0.30

FIXATION_TEXT = "+"
FIXATION_HEIGHT = 0.10
FIXATION_COLOR = "white"

TEXT_HEIGHT = 0.045
TEXT_WRAP = 1.3
TEXT_COLOR = "white"
FOOTER_HEIGHT = 0.035
FOOTER_Y = -0.42
