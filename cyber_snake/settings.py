"""Cyber Snake game configuration."""

# ----------------------------
# Window
# ----------------------------

WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700
WINDOW_TITLE = "Cyber Snake // Network Intrusion Simulator"

# ----------------------------
# Grid
# ----------------------------

CELL_SIZE = 20

GRID_COLUMNS = WINDOW_WIDTH // CELL_SIZE
GRID_ROWS = WINDOW_HEIGHT // CELL_SIZE

# ----------------------------
# Game timing
# ----------------------------

START_SPEED = 6
MIN_SPEED = 4
MAX_SPEED = 12

SPEED_INCREASE_SCORE = 3
SPEED_INCREASE_AMOUNT = 1

# ----------------------------
# Colors
# ----------------------------

BACKGROUND = (5, 8, 14)
GRID = (15, 24, 34)

TEXT = (220, 235, 245)
TEXT_DIM = (110, 130, 145)

CYAN = (0, 220, 255)
GREEN = (0, 255, 130)
RED = (255, 70, 90)
ORANGE = (255, 170, 60)
PURPLE = (180, 90, 255)
YELLOW = (255, 230, 80)

# ----------------------------
# Trace system
# ----------------------------

TRACE_START = 0
TRACE_MAX = 100

TRACE_WARNING = 60
TRACE_ALERT = 80
TRACE_LOCKDOWN = 95

# ----------------------------
# Scoring
# ----------------------------

DATA_POINTS = 100
INTEL_POINTS = 250
CREDENTIAL_POINTS = 500

# ----------------------------
# Overclock
# ----------------------------

OVERCLOCK_SPEED_MULTIPLIER = 1.8

OVERCLOCK_TRACE_PER_SECOND = 4

# ----------------------------
# Player
# ----------------------------

STARTING_CHAIN_LENGTH = 3

# ----------------------------
# Development
# ----------------------------

DEBUG = True