import math
import argparse
import pygame
import sys
from pathlib import Path
# Allow direct execution from VS Code as well as run_game.py.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.firewater.human_logger import HumanSessionLogger, action as logged_action

from game_engine.player import Player
from game_engine.level import Level, TOTAL_LEVELS

parser = argparse.ArgumentParser(description="FireWater playtest")
parser.add_argument("--level", type=int, choices=range(1, TOTAL_LEVELS + 1), default=1)
START_LEVEL = parser.parse_args().level


# =========================================================
# CONFIG
# =========================================================

pygame.init()

WIDTH = 1200
HEIGHT = 700
FPS = 60
HUD_HEIGHT = 82

# Debug/test control: visible HUD button + keyboard shortcut P.
PASS_BUTTON_RECT = pygame.Rect(365, 14, 128, 38)

MAX_LIVES = 1
HINT_TIME = 12000

INTRO_HOLD_TIME = 1200
INTRO_ZOOM_TIME = 0

LEVEL_CHEER_TIME = 1850
SUMMARY_TIME = 2400

DEATH_BLINK_MS = 900
DEATH_BLINK_INTERVAL = 150

ENDING_CEREMONY_TIME = 5200

screen = pygame.display.set_mode(
    (WIDTH, HEIGHT)
)

pygame.display.set_caption(
    "Fireboy & Watergirl - Temple Co-op"
)

clock = pygame.time.Clock()


def make_font(
    size,
    bold=False
):
    preferred = [
        "Arial Rounded MT Bold",
        "Trebuchet MS",
        "Segoe UI",
        "Arial",
    ]

    for name in preferred:
        path = pygame.font.match_font(
            name,
            bold=bold
        )

        if path:
            font = pygame.font.Font(
                path,
                size
            )

            font.set_bold(
                bold
            )

            return font

    return pygame.font.Font(
        None,
        size
    )


TITLE_FONT = make_font(
    34,
    True
)

UI_FONT = make_font(
    20,
    True
)

SMALL_FONT = make_font(
    17,
    False
)

MESSAGE_FONT = make_font(
    23,
    True
)

BIG_FONT = make_font(
    46,
    True
)


# =========================================================
# DRAW HELPERS
# =========================================================

def format_time(
    seconds
):
    minutes = int(
        seconds // 60
    )

    return (
        f"{minutes:02d}:"
        f"{seconds % 60:05.2f}"
    )


def draw_heart(
    surface,
    x,
    y,
    size,
    filled
):
    color = (
        (247, 126, 151)
        if filled
        else (201, 198, 202)
    )

    pygame.draw.circle(
        surface,
        color,
        (
            x + size // 4,
            y + size // 4
        ),
        size // 4
    )

    pygame.draw.circle(
        surface,
        color,
        (
            x + 3 * size // 4,
            y + size // 4
        ),
        size // 4
    )

    pygame.draw.polygon(
        surface,
        color,
        [
            (
                x,
                y + size // 4
            ),
            (
                x + size,
                y + size // 4
            ),
            (
                x + size // 2,
                y + size
            ),
        ]
    )


def draw_flower_icon(
    surface,
    x,
    y
):
    colors = [
        (247, 128, 118),
        (116, 187, 244),
        (247, 128, 118),
        (116, 187, 244),
    ]

    offsets = [
        (0, -4),
        (-4, 0),
        (4, 0),
        (0, 4)
    ]

    for color, (
        dx,
        dy
    ) in zip(
        colors,
        offsets
    ):
        pygame.draw.circle(
            surface,
            color,
            (
                x + dx,
                y + dy
            ),
            3
        )

    pygame.draw.circle(
        surface,
        (252, 220, 132),
        (x, y),
        2
    )


def wrap_text(
    text,
    font,
    max_width
):
    words = text.split()

    lines = []
    current = ""

    for word in words:
        test = (
            current
            + " "
            + word
        ).strip()

        if (
            font.size(test)[0]
            <= max_width
        ):
            current = test

        else:
            if current:
                lines.append(
                    current
                )

            current = word

    if current:
        lines.append(
            current
        )

    return lines


def draw_message_box(
    text
):
    lines = wrap_text(
        text,
        MESSAGE_FONT,
        720
    )

    box_h = (
        26
        + len(lines) * 32
    )

    box = pygame.Rect(
        220,
        185,
        760,
        box_h
    )

    pygame.draw.rect(
        screen,
        (255, 252, 246),
        box
    )

    pygame.draw.rect(
        screen,
        (211, 197, 176),
        box,
        2
    )

    for i, line in enumerate(
        lines
    ):
        text_surface = (
            MESSAGE_FONT.render(
                line,
                True,
                (78, 75, 70)
            )
        )

        text_rect = (
            text_surface.get_rect(
                center=(
                    WIDTH // 2,
                    box.y
                    + 22
                    + i * 32
                )
            )
        )

        screen.blit(
            text_surface,
            text_rect
        )


def draw_temple_background(
    surface,
    level
):
    """Draw the existing temple skin over an arbitrarily tall world."""
    surface.fill((250, 246, 236))

    brick_h = 44
    brick_w = 92
    world_h = surface.get_height()

    # Brickwork belongs to the world, not the screen.  This is important for
    # vertically scrolling levels: the pattern continues above/below camera.
    for row, y in enumerate(range(0, max(0, level.ground_y), brick_h)):
        offset = 0 if row % 2 == 0 else brick_w // 2

        for x in range(-offset, level.width, brick_w):
            rect = pygame.Rect(x, y, brick_w - 2, brick_h - 2)
            pygame.draw.rect(surface, (244, 237, 222), rect)
            pygame.draw.rect(surface, (224, 214, 194), rect, 1)

    if level.ground_y < world_h:
        pygame.draw.rect(
            surface,
            (226, 211, 181),
            (0, level.ground_y, level.width, world_h - level.ground_y)
        )

        pygame.draw.rect(
            surface,
            (199, 177, 139),
            (0, level.ground_y, level.width, 4)
        )

    for x in range(70, level.width, 180):
        y = level.ground_y - 8
        pygame.draw.line(surface, (139, 190, 143), (x, y), (x + 10, y - 8), 3)
        pygame.draw.circle(surface, (160, 205, 159), (x + 11, y - 9), 3)


def rects_overlap_horiz(
    a,
    b
):
    return (
        a.right > b.left
        and a.left < b.right
    )


# =========================================================
# GAME STATE
# =========================================================

current_level_number = START_LEVEL
level = Level(
    current_level_number
)

fireboy = Player(
    level.fire_spawn[0],
    level.fire_spawn[1],
    (247, 126, 108),
    "Fireboy",
    "fire"
)

watergirl = Player(
    level.water_spawn[0],
    level.water_spawn[1],
    (116, 180, 242),
    "Watergirl",
    "water"
)

lives = MAX_LIVES

level_deaths = 0
total_deaths = 0

level_start_ticks = (
    pygame.time.get_ticks()
)

total_completed_time = 0.0

total_flowers_collected = 0
total_flowers_available = 0

fire_safe = level.fire_spawn
water_safe = level.water_spawn

message = ""
message_until = 0

summary_active = False
summary_until = 0
summary_data = None

level_cheer_active = False
level_cheer_started = 0

intro_active = True
intro_started = (
    pygame.time.get_ticks()
)

game_complete = False

ending_phase = None
ending_phase_started = 0

death_state = None

fire_last_move = (
    pygame.time.get_ticks()
)

water_last_move = (
    pygame.time.get_ticks()
)

hint_text = ""


# =========================================================
# LEVEL / GENERAL HELPERS
# =========================================================

def flower_counts():
    total = len(
        level.flowers
    )

    collected = sum(
        1
        for flower in level.flowers
        if flower.collected
    )

    return (
        collected,
        total
    )


def show_message(
    text,
    ms=2800
):
    global message
    global message_until

    message = text

    message_until = (
        pygame.time.get_ticks()
        + ms
    )


def reset_safe_positions():
    global fire_safe
    global water_safe

    fire_safe = (
        level.fire_spawn
    )

    water_safe = (
        level.water_spawn
    )


def reset_idle_timers():
    global fire_last_move
    global water_last_move
    global hint_text

    now = (
        pygame.time.get_ticks()
    )

    fire_last_move = now
    water_last_move = now

    hint_text = ""


def start_intro():
    global intro_active
    global intro_started

    intro_active = True

    intro_started = (
        pygame.time.get_ticks()
    )


def rebuild_level(
    reset_timer=False
):
    global level
    global level_start_ticks

    level = Level(
        current_level_number
    )

    fireboy.teleport(
        level.fire_spawn,
        lock_input=True
    )

    watergirl.teleport(
        level.water_spawn,
        lock_input=True
    )

    for player in (fireboy, watergirl):
        player.expression = "normal"
        player.expression_until = 0

    reset_safe_positions()
    reset_idle_timers()

    if reset_timer:
        level_start_ticks = (
            pygame.time.get_ticks()
        )

    start_intro()


def manual_restart_level():
    global lives
    global level_deaths
    global death_state
    global level_cheer_active

    lives = MAX_LIVES
    level_deaths = 0

    death_state = None
    level_cheer_active = False

    rebuild_level(
        reset_timer=True
    )


# =========================================================
# TARGET LOGIC
# =========================================================

def target_active(
    target_id
):
    controls = [
        control
        for control in (
            level.buttons
            + level.levers
        )
        if target_id
        in control.target_ids
    ]

    if not controls:
        return False

    mode = level.target_modes.get(
        target_id,
        "any"
    )

    states = [
        control.active
        for control in controls
    ]

    if mode == "all":
        return all(
            states
        )

    return any(
        states
    )


# =========================================================
# CAMERA
# =========================================================

def map_view():
    """Fixed view of the playable map, excluding the empty upper quarter."""
    crop_top = level.height // 4
    visible_height = level.height - crop_top
    scale = min(WIDTH / level.width, (HEIGHT - HUD_HEIGHT) / visible_height)
    w = max(1, int(level.width * scale))
    h = max(1, int(visible_height * scale))
    return (WIDTH - w) // 2, HUD_HEIGHT + (HEIGHT - HUD_HEIGHT - h) // 2, w, h, crop_top


# =========================================================
# PHYSICS
# =========================================================

def solid_rects(
    include_crates=True
):
    rects = [
        platform.rect
        for platform in level.platforms
    ]

    rects += [
        door.rect
        for door in level.doors
    ]

    rects += [
        elevator.rect
        for elevator in level.elevators
    ]

    if include_crates:
        rects += [
            crate.rect
            for crate in level.crates
        ]

    return rects


def crate_blockers(
    crate
):
    rects = [
        platform.rect
        for platform in level.platforms
    ]

    rects += [
        door.rect
        for door in level.doors
    ]

    rects += [
        elevator.rect
        for elevator in level.elevators
    ]

    rects += [
        other.rect
        for other in level.crates
        if other is not crate
    ]

    return rects


def try_push_crate(
    crate,
    dx
):
    if dx == 0:
        return True

    old_x = (
        crate.rect.x
    )

    crate.rect.x += dx

    crate.rect.x = max(
        0,
        min(
            level.width
            - crate.rect.width,
            crate.rect.x
        )
    )

    for blocker in crate_blockers(
        crate
    ):
        if crate.rect.colliderect(
            blocker
        ):
            crate.rect.x = old_x
            return False

    return True


def move_player_x(
    player,
    dx
):
    if dx == 0:
        return

    player.pos_x += dx

    player.rect.x = round(
        player.pos_x
    )

    player.rect.x = max(
        0,
        min(
            level.width
            - player.rect.width,
            player.rect.x
        )
    )

    player.pos_x = float(
        player.rect.x
    )

    for crate in level.crates:
        if player.rect.colliderect(
            crate.rect
        ):
            try_push_crate(
                crate,
                dx
            )

            if dx > 0:
                player.rect.right = (
                    crate.rect.left
                )

            else:
                player.rect.left = (
                    crate.rect.right
                )

            player.pos_x = float(
                player.rect.x
            )

    solids = (
        [
            platform.rect
            for platform in level.platforms
        ]
        + [
            door.rect
            for door in level.doors
        ]
        + [
            elevator.rect
            for elevator in level.elevators
        ]
    )

    for solid in solids:
        if player.rect.colliderect(
            solid
        ):
            if dx > 0:
                player.rect.right = (
                    solid.left
                )

            else:
                player.rect.left = (
                    solid.right
                )

            player.pos_x = float(
                player.rect.x
            )


def move_player_y(
    player
):
    player.apply_gravity()

    old = (
        player.rect.copy()
    )

    player.pos_y += (
        player.vy
    )

    player.rect.y = round(
        player.pos_y
    )

    player.on_ground = False

    surfaces = solid_rects(
        include_crates=True
    )

    if player.vy > 0:
        candidates = []

        for surface in surfaces:
            if (
                rects_overlap_horiz(
                    player.rect,
                    surface
                )
                and old.bottom <= surface.top
                and player.rect.bottom
                >= surface.top
            ):
                candidates.append(
                    surface
                )

        if candidates:
            hit = min(
                candidates,
                key=lambda rect: rect.top
            )

            player.rect.bottom = (
                hit.top
            )

            player.pos_y = float(
                player.rect.y
            )

            player.vy = 0
            player.on_ground = True

    elif player.vy < 0:
        candidates = []

        for surface in surfaces:
            if (
                rects_overlap_horiz(
                    player.rect,
                    surface
                )
                and old.top >= surface.bottom
                and player.rect.top
                <= surface.bottom
            ):
                candidates.append(
                    surface
                )

        if candidates:
            hit = max(
                candidates,
                key=lambda rect: rect.bottom
            )

            player.rect.top = (
                hit.bottom
            )

            player.pos_y = float(
                player.rect.y
            )

            player.vy = 0

    if (
        player.rect.bottom
        >= level.ground_y
    ):
        player.rect.bottom = (
            level.ground_y
        )

        player.pos_y = float(
            player.rect.y
        )

        player.vy = 0
        player.on_ground = True


def update_crates():
    for crate in level.crates:
        crate.vy = min(
            crate.vy + 0.6,
            10
        )

        old = (
            crate.rect.copy()
        )

        crate.rect.y += int(
            crate.vy
        )

        crate.on_ground = False

        surfaces = (
            [
                platform.rect
                for platform
                in level.platforms
            ]
            + [
                door.rect
                for door
                in level.doors
            ]
            + [
                elevator.rect
                for elevator
                in level.elevators
            ]
            + [
                other.rect
                for other
                in level.crates
                if other is not crate
            ]
        )

        if crate.vy >= 0:
            candidates = []

            for surface in surfaces:
                if (
                    rects_overlap_horiz(
                        crate.rect,
                        surface
                    )
                    and old.bottom <= surface.top
                    and crate.rect.bottom
                    >= surface.top
                ):
                    candidates.append(
                        surface
                    )

            if candidates:
                hit = min(
                    candidates,
                    key=lambda rect: rect.top
                )

                crate.rect.bottom = (
                    hit.top
                )

                crate.vy = 0
                crate.on_ground = True

        if (
            crate.rect.bottom
            >= level.ground_y
        ):
            crate.rect.bottom = (
                level.ground_y
            )

            crate.vy = 0
            crate.on_ground = True


def carry_with_elevator(
    elevator,
    old_rect,
    dy
):
    if dy == 0:
        return

    for obj in (
        [fireboy, watergirl]
        + level.crates
    ):
        rect = obj.rect

        standing = (
            abs(
                rect.bottom
                - old_rect.top
            ) <= 4
            and rect.right > old_rect.left
            and rect.left < old_rect.right
        )

        if standing:
            rect.y += dy

            if hasattr(
                obj,
                "pos_y"
            ):
                obj.pos_y = float(
                    rect.y
                )


def resolve_door_overlap(
    door
):
    for obj in (
        [fireboy, watergirl]
        + level.crates
    ):
        rect = obj.rect

        if not rect.colliderect(
            door.rect
        ):
            continue

        left_push = (
            rect.right
            - door.rect.left
        )

        right_push = (
            door.rect.right
            - rect.left
        )

        if left_push <= right_push:
            rect.right = (
                door.rect.left
            )

        else:
            rect.left = (
                door.rect.right
            )

        if hasattr(
            obj,
            "pos_x"
        ):
            obj.pos_x = float(
                rect.x
            )


# =========================================================
# SAFE POSITION / HAZARDS
# =========================================================

def compatible_with_hazard(
    player,
    hazard
):
    if hazard.type == "acid":
        return False

    if hazard.type == "lava":
        return (
            player.element == "fire"
        )

    if hazard.type == "water":
        return (
            player.element == "water"
        )

    return True


def current_danger(
    player
):
    for hazard in level.hazards:
        if (
            player.rect.colliderect(
                hazard.rect
            )
            and not compatible_with_hazard(
                player,
                hazard
            )
        ):
            return hazard.type

    return None


def safe_for_checkpoint(
    player
):
    if not player.on_ground:
        return False

    for hazard in level.hazards:
        if player.rect.colliderect(
            hazard.rect.inflate(
                60,
                30
            )
        ):
            return False

    for door in level.doors:
        if player.rect.colliderect(
            door.rect.inflate(
                20,
                10
            )
        ):
            return False

    return True


def update_safe_positions():
    global fire_safe
    global water_safe

    if safe_for_checkpoint(
        fireboy
    ):
        fire_safe = (
            fireboy.rect.topleft
        )

    if safe_for_checkpoint(
        watergirl
    ):
        water_safe = (
            watergirl.rect.topleft
        )


def death_explanation(
    player,
    hazard_type
):
    if hazard_type == "acid":
        return (
            "Green acid is deadly "
            "to both characters."
        )

    if (
        player.element == "fire"
        and hazard_type == "water"
    ):
        return (
            "Fireboy cannot touch water. "
            "Water is safe only for Watergirl."
        )

    if (
        player.element == "water"
        and hazard_type == "lava"
    ):
        return (
            "Watergirl cannot touch lava. "
            "Lava is safe only for Fireboy."
        )

    return (
        "That hazard is dangerous."
    )


# =========================================================
# DEATH ANIMATION
# =========================================================

def start_death(
    player,
    hazard_type
):
    global death_state
    global lives
    global level_deaths
    global total_deaths

    if death_state is not None:
        return

    lives -= 1
    level_deaths += 1
    total_deaths += 1

    death_state = {
        "player": player,
        "hazard": hazard_type,
        "started": pygame.time.get_ticks(),
    }

    suffix = " Restarting this level from the beginning."

    show_message(
        death_explanation(
            player,
            hazard_type
        )
        + suffix,
        1800
    )


def update_death_animation(
    now
):
    global death_state
    global lives

    if death_state is None:
        return

    elapsed = (
        now
        - death_state["started"]
    )

    if elapsed < DEATH_BLINK_MS:
        return

    lives = MAX_LIVES
    # Both players and every interactive object reset together.
    rebuild_level(reset_timer=False)

    death_state = None

    reset_idle_timers()


def player_visible(
    player,
    now
):
    if death_state is None:
        return True

    if (
        death_state["player"]
        is not player
    ):
        return True

    elapsed = (
        now
        - death_state["started"]
    )

    phase = int(
        elapsed
        // DEATH_BLINK_INTERVAL
    )

    return (
        phase % 2 == 0
    )


# =========================================================
# HINTS
# =========================================================

def horizontal_distance(
    a,
    b
):
    if a.right < b.left:
        return (
            b.left
            - a.right
        )

    if b.right < a.left:
        return (
            a.left
            - b.right
        )

    return 0


def contextual_hint(
    player
):
    near = 135

    for hazard in level.hazards:
        if (
            horizontal_distance(
                player.rect,
                hazard.rect
            )
            <= near
        ):
            if hazard.type == "acid":
                return (
                    "Hint: green acid hurts both characters."
                )

            if hazard.type == "lava":
                if player.element == "fire":
                    return (
                        "Hint: Fireboy can safely cross lava."
                    )

                return (
                    "Hint: Watergirl must jump over lava."
                )

            if hazard.type == "water":
                if player.element == "water":
                    return (
                        "Hint: Watergirl can safely cross water."
                    )

                return (
                    "Hint: Fireboy must jump over water."
                )

    for button in level.buttons:
        if (
            horizontal_distance(
                player.rect,
                button.rect
            )
            <= near
        ):
            if (
                button.required_players
                == 2
            ):
                return (
                    "Hint: two dots means BOTH characters are required."
                )

            if button.allow_crate:
                return (
                    "Hint: the gray mark means this plate can be held by the stone."
                )

            return (
                "Hint: one dot means one eligible character must keep holding the plate."
            )

    for lever in level.levers:
        if (
            horizontal_distance(
                player.rect,
                lever.base_rect
            )
            <= near
        ):
            if (
                lever.owner == "fire"
                and player.element != "fire"
            ):
                return (
                    "Hint: the red lever belongs to Fireboy."
                )

            if (
                lever.owner == "water"
                and player.element != "water"
            ):
                return (
                    "Hint: the blue lever belongs to Watergirl."
                )

            if (
                lever.required_players
                == 2
            ):
                return (
                    "Hint: both characters must walk through this two-dot lever together."
                )

            return (
                "Hint: walk RIGHT through a lever to switch it ON; "
                "walk LEFT through it to switch it OFF."
            )

    for crate in level.crates:
        if (
            horizontal_distance(
                player.rect,
                crate.rect
            )
            <= near
        ):
            return (
                "Hint: push the stone onto a gray-marked floor switch."
            )

    return (
        "Hint: both characters must reach their matching exit doors."
    )


# =========================================================
# FLOWERS / EXITS
# =========================================================

def update_flowers(
    now
):
    for flower in level.flowers:
        if flower.try_collect(
            fireboy,
            now
        ):
            fireboy.celebrate()

        if flower.try_collect(
            watergirl,
            now
        ):
            watergirl.celebrate()


def update_exit_doors():
    for exit_door in level.exits:
        matching_rect = (
            fireboy.rect
            if exit_door.element == "fire"
            else watergirl.rect
        )

        exit_door.update(
            matching_rect
        )


def exits_reached():
    """A level is ready to finish as soon as BOTH matching doors are open.

    Players only need to approach/touch their matching doorway long enough for
    its sliding leaf to open. They do not need to stand centered in the frame.
    """
    fire_exit = next(
        (
            exit_door
            for exit_door
            in level.exits
            if exit_door.element == "fire"
        ),
        None
    )

    water_exit = next(
        (
            exit_door
            for exit_door
            in level.exits
            if exit_door.element == "water"
        ),
        None
    )

    fire_ok = (
        fire_exit is not None
        and fire_exit.is_open()
    )

    water_ok = (
        water_exit is not None
        and water_exit.is_open()
    )

    return fire_ok, water_ok


# =========================================================
# LEVEL CHEER / SUMMARY
# =========================================================

def start_level_cheer():
    global level_cheer_active
    global level_cheer_started

    if level_cheer_active:
        return

    level_cheer_active = True

    level_cheer_started = (
        pygame.time.get_ticks()
    )


def finish_level():
    global summary_active
    global summary_until
    global summary_data

    global total_completed_time
    global total_flowers_collected
    global total_flowers_available

    elapsed = (
        pygame.time.get_ticks()
        - level_start_ticks
    ) / 1000.0

    flowers_c, flowers_t = (
        flower_counts()
    )

    total_completed_time += (
        elapsed
    )

    total_flowers_collected += (
        flowers_c
    )

    total_flowers_available += (
        flowers_t
    )

    summary_data = {
        "level": current_level_number,
        "name": level.name,
        "time": elapsed,
        "deaths": level_deaths,
        "flowers": (
            flowers_c,
            flowers_t
        ),
    }

    summary_active = True

    summary_until = (
        pygame.time.get_ticks()
        + SUMMARY_TIME
    )


def start_final_ending():
    global ending_phase
    global ending_phase_started
    global game_complete

    # Per-level "Za a!" has already happened.
    # Final sequence starts directly with the award ceremony.
    ending_phase = "ceremony"

    ending_phase_started = (
        pygame.time.get_ticks()
    )

    game_complete = False


def advance_level():
    global current_level_number
    global level

    global lives
    global level_deaths

    global level_start_ticks

    global summary_active
    global level_cheer_active

    summary_active = False
    level_cheer_active = False

    if (
        current_level_number
        >= TOTAL_LEVELS
    ):
        start_final_ending()
        return

    current_level_number += 1

    level = Level(
        current_level_number
    )

    lives = MAX_LIVES
    level_deaths = 0

    fireboy.teleport(
        level.fire_spawn,
        lock_input=True
    )

    watergirl.teleport(
        level.water_spawn,
        lock_input=True
    )

    reset_safe_positions()
    reset_idle_timers()

    level_start_ticks = (
        pygame.time.get_ticks()
    )

    start_intro()


def pass_level_for_testing():
    """Immediately skip the current level for rapid play-testing.

    This deliberately bypasses win animation and summary, and clears any
    transient intro/death/message state before loading the next level.
    """
    global summary_active
    global level_cheer_active
    global death_state
    global intro_active
    global message
    global message_until

    summary_active = False
    level_cheer_active = False
    death_state = None
    intro_active = False
    message = ""
    message_until = 0

    advance_level()


def draw_tutorial_world_labels(world):
    # The HUD already identifies the level.  Keep the playfield clean.
    return


# =========================================================
# WORLD RENDERING / CAMERA / INTRO
# =========================================================

def build_world_surface(
    now
):
    update_exit_doors()

    world = pygame.Surface(
        (
            level.width,
            level.height
        )
    )

    draw_temple_background(
        world,
        level
    )

    # Draw sliding gates BEFORE platforms so when a gate opens upward,
    # it visually disappears behind the ceiling/floor above instead of
    # painting over the next corridor.
    for door in level.doors:
        door.draw(
            world
        )

    # Draw solid temple floors next, then the recessed pools.
    # This lets lava/water/acid visually cut INTO platform surfaces.
    for platform in level.platforms:
        platform.draw(
            world
        )

    for hazard in level.hazards:
        hazard.draw(
            world
        )

    for elevator in level.elevators:
        elevator.draw(
            world
        )

    for button in level.buttons:
        button.draw(
            world
        )

    for lever in level.levers:
        lever.draw(
            world
        )

    for crate in level.crates:
        crate.draw(
            world
        )

    for flower in level.flowers:
        flower.draw(
            world,
            now
        )

    draw_tutorial_world_labels(
        world
    )

    fire_ok, water_ok = (
        exits_reached()
    )

    for exit_door in level.exits:
        active = (
            fire_ok
            if exit_door.element == "fire"
            else water_ok
        )

        exit_door.draw(
            world,
            active=active
        )

    if player_visible(
        fireboy,
        now
    ):
        fireboy.draw(
            world,
            now
        )

    if player_visible(
        watergirl,
        now
    ):
        watergirl.draw(
            world,
            now
        )

    return world


def render_gameplay_world(now):
    world = build_world_surface(now)
    x, y, w, h, crop_top = map_view()
    visible_height = level.height - crop_top
    playable_world = world.subsurface((0, crop_top, level.width, visible_height))
    screen.fill((250, 246, 236))
    screen.blit(pygame.transform.smoothscale(playable_world, (w, h)), (x, y))
    scale_y = h / visible_height
    # Return the original world-coordinate origin for celebration overlays.
    return x, y - crop_top * scale_y, w / level.width, scale_y


def draw_level_intro(now):
    """Same fixed view as gameplay; no zoom or camera motion."""
    render_gameplay_world(now)
    draw_ui()


# =========================================================
# UI
# =========================================================

def draw_ui():
    """Pastel, compact info bar with cleaner spacing."""
    # Lighter pastel HUD to avoid the heavy dark strip.
    hud_bg = pygame.Surface((WIDTH, HUD_HEIGHT), pygame.SRCALPHA)
    hud_bg.fill((255, 249, 239, 235))
    screen.blit(hud_bg, (0, 0))

    pygame.draw.line(screen, (220, 204, 181), (0, HUD_HEIGHT - 1), (WIDTH, HUD_HEIGHT - 1), 2)

    title_font = make_font(28, True)
    title = title_font.render(
        f"LEVEL {current_level_number}/{TOTAL_LEVELS}", True, (72, 68, 61)
    )
    screen.blit(title, (22, 7))

    subtitle = SMALL_FONT.render(f"{level.name} [{level.split.upper()}]", True, (124, 116, 104))
    screen.blit(subtitle, (24, 45))

    # Lives stay on the left section.
    for i in range(MAX_LIVES):
        draw_heart(screen, 228 + i * 29, 13, 19, i < lives)

    # Fast test button. It is intentionally compact and kept in the unused
    # center section of the HUD so it never overlaps time/flower/death stats.
    pass_hover = PASS_BUTTON_RECT.collidepoint(pygame.mouse.get_pos())
    pass_fill = (255, 222, 196) if pass_hover else (255, 239, 220)
    pass_border = (222, 180, 138)
    pygame.draw.rect(screen, pass_fill, PASS_BUTTON_RECT, border_radius=9)
    pygame.draw.rect(screen, pass_border, PASS_BUTTON_RECT, 2, border_radius=9)

    pass_font = make_font(16, True)
    pass_surface = pass_font.render(
        "PASS LEVEL  [P]", True, (109, 82, 62)
    )
    screen.blit(
        pass_surface,
        pass_surface.get_rect(center=PASS_BUTTON_RECT.center)
    )

    # Keyboard instructions stay hidden to keep the top bar clean.

    live_time = (pygame.time.get_ticks() - level_start_ticks) / 1000.0
    time_surface = UI_FONT.render(
        "TIME  " + format_time(live_time), True, (75, 72, 67)
    )
    screen.blit(time_surface, time_surface.get_rect(topright=(WIDTH - 22, 8)))

    flowers_c, flowers_t = flower_counts()
    stats_y = 47

    deaths_surface = SMALL_FONT.render(
        f"DEATHS {level_deaths}", True, (125, 118, 121)
    )
    deaths_rect = deaths_surface.get_rect(topright=(WIDTH - 24, stats_y))
    screen.blit(deaths_surface, deaths_rect)

    flower_surface = SMALL_FONT.render(
        f"FLOWERS {flowers_c}/{flowers_t}", True, (84, 80, 74)
    )

    # Place flowers dynamically to the LEFT of deaths with a guaranteed gap.
    stats_gap = 52
    flower_rect = flower_surface.get_rect(
        topright=(deaths_rect.left - stats_gap, stats_y)
    )
    draw_flower_icon(screen, flower_rect.left - 17, flower_rect.centery + 1)
    screen.blit(flower_surface, flower_rect)


# =========================================================
# CHEER BUBBLES
# =========================================================

def draw_speech_bubble(
    text,
    anchor_x,
    anchor_y
):
    bubble_font = make_font(
        24,
        True
    )

    text_surface = bubble_font.render(
        text,
        True,
        (86, 78, 78)
    )

    bubble = pygame.Rect(
        0,
        0,
        text_surface.get_width() + 32,
        text_surface.get_height() + 20
    )

    bubble.midbottom = (
        anchor_x,
        anchor_y - 18
    )

    pygame.draw.rect(
        screen,
        (255, 252, 246),
        bubble
    )

    pygame.draw.rect(
        screen,
        (150, 133, 126),
        bubble,
        2
    )

    tail = [
        (
            anchor_x - 7,
            bubble.bottom
        ),
        (
            anchor_x + 4,
            bubble.bottom
        ),
        (
            anchor_x,
            bubble.bottom + 10
        ),
    ]

    pygame.draw.polygon(
        screen,
        (255, 252, 246),
        tail
    )

    screen.blit(
        text_surface,
        text_surface.get_rect(
            center=bubble.center
        )
    )



def draw_level_cheer(
    now
):
    """Celebrate exactly where the players opened their exit doors.

    No center-stage teleport: gameplay freezes at the winning positions, then
    both characters make two small hops in place before the summary appears.
    """
    elapsed = now - level_cheer_started

    fire_old = fireboy.rect.copy()
    water_old = watergirl.rect.copy()

    # Two compact hops over the celebration interval.
    jump_offset = 0
    if elapsed >= 220:
        jump_elapsed = min(elapsed - 220, 1080)
        # 2 complete hops over ~1.08 s. abs(sin) gives positive lift twice.
        jump_phase = jump_elapsed / 270.0
        jump_offset = int(
            abs(math.sin(jump_phase * math.pi)) * 22
        )

    fireboy.rect.y = fire_old.y - jump_offset
    watergirl.rect.y = water_old.y - jump_offset

    view_x, view_y, scale_x, scale_y = render_gameplay_world(now)
    draw_ui()

    # Slight dim only; preserve the actual winning scene and door locations.
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((255, 248, 238, 38))
    screen.blit(overlay, (0, 0))

    fire_screen_x = int(view_x + fireboy.rect.centerx * scale_x)
    fire_screen_y = int(view_y + fireboy.rect.top * scale_y)
    water_screen_x = int(view_x + watergirl.rect.centerx * scale_x)
    water_screen_y = int(view_y + watergirl.rect.top * scale_y)

    # A quick heart appears between their actual winning positions.
    if 120 <= elapsed <= 720:
        heart_x = int((fire_screen_x + water_screen_x) / 2)
        heart_y = int((fire_screen_y + water_screen_y) / 2) - 32
        draw_floating_heart(
            heart_x,
            heart_y,
            13,
            alpha=235
        )

    if elapsed >= 690:
        draw_speech_bubble(
            "Za a!",
            fire_screen_x,
            fire_screen_y
        )
        draw_speech_bubble(
            "Za a!",
            water_screen_x,
            water_screen_y
        )

    fireboy.rect = fire_old
    watergirl.rect = water_old


# =========================================================
# SUMMARY / FINAL
# =========================================================


def draw_summary():
    overlay = pygame.Surface(
        (
            WIDTH,
            HEIGHT
        ),
        pygame.SRCALPHA
    )

    overlay.fill(
        (255, 248, 238, 190)
    )

    screen.blit(
        overlay,
        (0, 0)
    )

    box = pygame.Rect(
        330,
        190,
        540,
        300
    )

    pygame.draw.rect(
        screen,
        (255, 252, 246),
        box
    )

    pygame.draw.rect(
        screen,
        (214, 188, 147),
        box,
        3
    )

    title = BIG_FONT.render(
        f"LEVEL {summary_data['level']} COMPLETE!",
        True,
        (226, 177, 85)
    )

    screen.blit(
        title,
        title.get_rect(
            center=(
                WIDTH // 2,
                245
            )
        )
    )

    lines = [
        summary_data["name"],
        f"TIME      {format_time(summary_data['time'])}",
        f"DEATHS    {summary_data['deaths']}",
        (
            f"FLOWERS   "
            f"{summary_data['flowers'][0]}/"
            f"{summary_data['flowers'][1]}"
        ),
    ]

    y = 300

    for line in lines:
        text_surface = UI_FONT.render(
            line,
            True,
            (84, 78, 71)
        )

        screen.blit(
            text_surface,
            text_surface.get_rect(
                center=(
                    WIDTH // 2,
                    y
                )
            )
        )

        y += 42


def draw_final():
    overlay = pygame.Surface(
        (
            WIDTH,
            HEIGHT
        ),
        pygame.SRCALPHA
    )

    overlay.fill(
        (255, 248, 238, 210)
    )

    screen.blit(
        overlay,
        (0, 0)
    )

    box = pygame.Rect(
        290,
        170,
        620,
        350
    )

    pygame.draw.rect(
        screen,
        (255, 252, 246),
        box
    )

    pygame.draw.rect(
        screen,
        (214, 188, 147),
        box,
        3
    )

    title = BIG_FONT.render(
        "TEMPLE COMPLETE!",
        True,
        (226, 177, 85)
    )

    screen.blit(
        title,
        title.get_rect(
            center=(
                WIDTH // 2,
                235
            )
        )
    )

    stats = [
        (
            f"TOTAL TIME      "
            f"{format_time(total_completed_time)}"
        ),
        f"TOTAL DEATHS    {total_deaths}",
        (
            f"TOTAL FLOWERS   "
            f"{total_flowers_collected}/"
            f"{total_flowers_available}"
        ),
    ]

    y = 320

    for line in stats:
        text_surface = UI_FONT.render(
            line,
            True,
            (84, 78, 71)
        )

        screen.blit(
            text_surface,
            text_surface.get_rect(
                center=(
                    WIDTH // 2,
                    y
                )
            )
        )

        y += 46

    again = SMALL_FONT.render(
        "Press ENTER to play again.",
        True,
        (132, 124, 114)
    )

    screen.blit(
        again,
        again.get_rect(
            center=(
                WIDTH // 2,
                470
            )
        )
    )


# =========================================================
# FINAL CEREMONY
# =========================================================

def draw_medal(
    center_x,
    center_y,
    ribbon_color
):
    pygame.draw.polygon(
        screen,
        ribbon_color,
        [
            (
                center_x - 9,
                center_y - 18
            ),
            (
                center_x - 2,
                center_y
            ),
            (
                center_x + 3,
                center_y
            ),
            (
                center_x + 10,
                center_y - 18
            ),
        ]
    )

    pygame.draw.circle(
        screen,
        (190, 148, 67),
        (
            center_x,
            center_y + 5
        ),
        12
    )

    pygame.draw.circle(
        screen,
        (249, 211, 113),
        (
            center_x,
            center_y + 5
        ),
        10
    )


def draw_yellow_presenter(
    x,
    y,
    celebrating=False
):
    body = pygame.Rect(
        x,
        y,
        42,
        56
    )

    # Raised arms make the third character visibly celebrate with the pair.
    arm_color = (250, 213, 119)
    outline = (151, 132, 109)

    if celebrating:
        pygame.draw.line(
            screen,
            outline,
            (body.x + 5, body.y + 26),
            (body.x - 13, body.y + 8),
            7
        )
        pygame.draw.line(
            screen,
            arm_color,
            (body.x + 5, body.y + 26),
            (body.x - 13, body.y + 8),
            4
        )
        pygame.draw.line(
            screen,
            outline,
            (body.right - 5, body.y + 26),
            (body.right + 13, body.y + 8),
            7
        )
        pygame.draw.line(
            screen,
            arm_color,
            (body.right - 5, body.y + 26),
            (body.right + 13, body.y + 8),
            4
        )

    pygame.draw.rect(
        screen,
        outline,
        body.inflate(4, 4)
    )

    pygame.draw.rect(
        screen,
        arm_color,
        body
    )

    hair_color = (125, 73, 45)

    curls = [
        (body.x + 5, body.y - 3),
        (body.x + 13, body.y - 8),
        (body.x + 21, body.y - 9),
        (body.x + 29, body.y - 7),
        (body.x + 37, body.y - 2),
        (body.x + 4, body.y + 5),
        (body.x + 38, body.y + 6),
    ]

    for cx, cy in curls:
        pygame.draw.circle(
            screen,
            hair_color,
            (cx, cy),
            7
        )

    if celebrating:
        # Sunglasses + smug >:) vibe.
        glass_y = body.y + 16
        left_lens = pygame.Rect(body.x + 7, glass_y, 10, 7)
        right_lens = pygame.Rect(body.x + 25, glass_y, 10, 7)
        pygame.draw.rect(screen, (20, 20, 22), left_lens, border_radius=2)
        pygame.draw.rect(screen, (20, 20, 22), right_lens, border_radius=2)
        pygame.draw.rect(screen, (52, 52, 56), left_lens, 1, border_radius=2)
        pygame.draw.rect(screen, (52, 52, 56), right_lens, 1, border_radius=2)
        pygame.draw.line(screen, (20, 20, 22), left_lens.midright, right_lens.midleft, 2)
        pygame.draw.line(screen, (255, 255, 255), (left_lens.x + 2, left_lens.y + 1), (left_lens.right - 3, left_lens.y + 1), 1)
        pygame.draw.line(screen, (255, 255, 255), (right_lens.x + 2, right_lens.y + 1), (right_lens.right - 3, right_lens.y + 1), 1)

        ink = (91, 82, 77)
        # Angular smirk to read like >:)
        pygame.draw.line(screen, ink, (body.x + 14, body.y + 32), (body.x + 18, body.y + 29), 2)
        pygame.draw.line(screen, ink, (body.x + 18, body.y + 29), (body.x + 29, body.y + 33), 2)
        pygame.draw.line(screen, ink, (body.x + 29, body.y + 33), (body.x + 33, body.y + 29), 2)
    else:
        pygame.draw.rect(
            screen,
            (91, 82, 77),
            (body.x + 10, body.y + 18, 3, 3)
        )
        pygame.draw.rect(
            screen,
            (91, 82, 77),
            (body.x + 29, body.y + 18, 3, 3)
        )


def draw_rainbow_banner(now):
    # Proper arch rainbow over the trio.
    rainbow_layer = pygame.Surface((WIDTH, 270), pygame.SRCALPHA)
    colors = [
        (247, 126, 122),
        (250, 176, 104),
        (252, 219, 112),
        (139, 211, 145),
        (112, 190, 240),
        (168, 145, 231),
    ]

    arc_rect = pygame.Rect(110, 55, WIDTH - 220, 250)
    band = 14

    # 0 -> pi gives a top arch instead of an upside-down U.
    for i, color in enumerate(colors):
        rect = arc_rect.inflate(-i * band * 2, -i * band * 2)
        pygame.draw.arc(
            rainbow_layer,
            color,
            rect,
            0,
            math.pi,
            band
        )

    screen.blit(rainbow_layer, (0, 0))


def draw_ending_sparkles(now):
    # Deterministic twinkles: no random state, so animation is stable.
    points = [
        (125, 105), (210, 155), (300, 92), (390, 145),
        (485, 72), (575, 130), (665, 82), (760, 142),
        (850, 94), (945, 150), (1040, 104), (1110, 185),
        (175, 245), (315, 220), (880, 225), (1020, 250),
    ]

    for i, (x, y) in enumerate(points):
        pulse = (math.sin(now * 0.008 + i * 1.37) + 1.0) * 0.5
        radius = 2 + int(pulse * 5)
        color = (255, 245, 171) if i % 2 == 0 else (255, 255, 244)

        pygame.draw.line(
            screen, color,
            (x - radius, y),
            (x + radius, y),
            2
        )
        pygame.draw.line(
            screen, color,
            (x, y - radius),
            (x, y + radius),
            2
        )

        if radius >= 5:
            pygame.draw.circle(screen, color, (x, y), 2)

def draw_floating_heart(
    x,
    y,
    size,
    alpha=255
):
    heart_surface = pygame.Surface(
        (
            size * 2,
            size * 2
        ),
        pygame.SRCALPHA
    )

    color = (
        247,
        87,
        113,
        alpha
    )

    pygame.draw.circle(
        heart_surface,
        color,
        (
            size // 2,
            size // 2
        ),
        size // 2
    )

    pygame.draw.circle(
        heart_surface,
        color,
        (
            size + size // 2,
            size // 2
        ),
        size // 2
    )

    pygame.draw.polygon(
        heart_surface,
        color,
        [
            (
                0,
                size // 2
            ),
            (
                size * 2,
                size // 2
            ),
            (
                size,
                size * 2
            ),
        ]
    )

    screen.blit(
        heart_surface,
        (
            x - size,
            y - size
        )
    )


def draw_ending_ceremony(
    now
):
    # Bright sky/temple ending backdrop.
    screen.fill((247, 245, 235))

    for y in range(0, 545, 5):
        t = y / 545.0
        sky = (
            int(229 + 24 * t),
            int(242 + 10 * t),
            int(255 - 10 * t),
        )
        pygame.draw.rect(screen, sky, (0, y, WIDTH, 5))

    # Soft temple floor at the bottom.
    pygame.draw.rect(
        screen,
        (226, 211, 181),
        (0, 545, WIDTH, 155)
    )
    pygame.draw.rect(
        screen,
        (199, 177, 139),
        (0, 545, WIDTH, 6)
    )

    draw_rainbow_banner(now)
    draw_ending_sparkles(now)

    elapsed = now - ending_phase_started

    title = BIG_FONT.render(
        "Xin cam on",
        True,
        (226, 156, 66)
    )
    title_shadow = BIG_FONT.render(
        "Xin cam on",
        True,
        (165, 112, 73)
    )
    title_rect = title.get_rect(center=(WIDTH // 2 - 38, 205))
    screen.blit(title_shadow, title_rect.move(3, 4))
    screen.blit(title, title_rect)

    draw_floating_heart(title_rect.right + 24, 205, 15)
    draw_floating_heart(title_rect.right + 61, 205, 15)

    # Repeating jump animation. Each jump has an airborne phase followed by
    # a short landing pause, so it looks like jump-jump-jump rather than float.
    cycle_ms = 900
    local = (elapsed % cycle_ms) / cycle_ms
    if local < 0.64:
        jump_t = local / 0.64
        jump_curve = math.sin(jump_t * math.pi)
    else:
        jump_curve = 0.0

    jump_h = int(78 * jump_curve)

    # Tiny phase variation keeps the trio alive while still feeling synchronized.
    center_local = ((elapsed + 90) % cycle_ms) / cycle_ms
    if center_local < 0.64:
        center_t = center_local / 0.64
        center_jump = int(84 * math.sin(center_t * math.pi))
    else:
        center_jump = 0

    fire_old = fireboy.rect.copy()
    water_old = watergirl.rect.copy()
    fire_expr = fireboy.expression
    water_expr = watergirl.expression
    fire_expr_until = fireboy.expression_until
    water_expr_until = watergirl.expression_until

    fireboy.rect.topleft = (430, 493 - jump_h)
    watergirl.rect.topleft = (740, 493 - jump_h)

    # Happy >v< faces for the whole celebration.
    fireboy.expression = "flower"
    watergirl.expression = "flower"
    fireboy.expression_until = now + 1000
    watergirl.expression_until = now + 1000

    # Shadows shrink while the characters are in the air.
    shadow_w = max(16, 42 - int(jump_curve * 20))
    for cx in (fireboy.rect.centerx, WIDTH // 2, watergirl.rect.centerx):
        pygame.draw.ellipse(
            screen,
            (191, 174, 150),
            (cx - shadow_w // 2, 536, shadow_w, 8)
        )

    fireboy.draw(screen, now)
    watergirl.draw(screen, now)

    draw_yellow_presenter(
        WIDTH // 2 - 21,
        479 - center_jump,
        celebrating=True
    )

    # Medals appear after the first bounce and stay on the heroes.
    if elapsed >= 700:
        draw_medal(
            fireboy.rect.centerx,
            fireboy.rect.top + 50,
            (242, 113, 105)
        )
        draw_medal(
            watergirl.rect.centerx,
            watergirl.rect.top + 50,
            (105, 168, 235)
        )

    # Extra rising hearts after the second jump.
    if elapsed >= 1500:
        heart_elapsed = elapsed - 1500
        for i in range(10):
            local_t = (heart_elapsed - i * 170) / 1000.0
            if local_t < 0:
                continue

            direction = -1 if i % 2 == 0 else 1
            hx = (
                WIDTH // 2
                + direction * (38 + i * 11)
                + int(direction * local_t * 16)
            )
            hy = 455 - int(local_t * 58) - (i % 3) * 7
            alpha = max(0, 255 - int(local_t * 65))

            if alpha > 0:
                draw_floating_heart(hx, hy, 8, alpha)

    fireboy.rect = fire_old
    watergirl.rect = water_old
    fireboy.expression = fire_expr
    watergirl.expression = water_expr
    fireboy.expression_until = fire_expr_until
    watergirl.expression_until = water_expr_until


# =========================================================
# PLAYER ID ENTRY (before starting the first level)
# =========================================================
def ask_player_ids():
    """Collect anonymous player IDs; ESC cancels the game."""
    fields = ["", ""]
    active = 0
    error = ""
    boxes = [pygame.Rect(405, 292, 390, 51), pygame.Rect(405, 386, 390, 51)]
    pygame.key.start_text_input()
    try:
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for i, rect in enumerate(boxes):
                        if rect.collidepoint(event.pos):
                            active = i
                    if pygame.Rect(460, 488, 280, 53).collidepoint(event.pos):
                        if all(s.strip() for s in fields) and fields[0].strip() != fields[1].strip():
                            return tuple(s.strip() for s in fields)
                        error = "Enter two different player IDs."
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return None
                    if event.key == pygame.K_TAB:
                        active = (active + 1) % 2
                    elif event.key == pygame.K_BACKSPACE:
                        fields[active] = fields[active][:-1]
                    elif event.key == pygame.K_RETURN:
                        if active == 0:
                            active = 1
                        elif all(s.strip() for s in fields) and fields[0].strip() != fields[1].strip():
                            return tuple(s.strip() for s in fields)
                        else:
                            error = "Enter two different player IDs."
                if event.type == pygame.TEXTINPUT:
                    clean = ''.join(ch for ch in event.text if ch.isascii() and (ch.isalnum() or ch in '-_'))
                    fields[active] = (fields[active] + clean)[:32]
                    error = ""
            screen.fill((250, 246, 236))
            title = TITLE_FONT.render("PLAYER REGISTRATION", True, (80, 73, 65))
            screen.blit(title, title.get_rect(center=(WIDTH//2, 172)))
            subtitle = UI_FONT.render("Enter IDs before starting a recorded session", True, (121, 110, 98))
            screen.blit(subtitle, subtitle.get_rect(center=(WIDTH//2, 218)))
            for i, (label, rect) in enumerate(zip(("Fireboy ID", "Watergirl ID"), boxes)):
                heading = UI_FONT.render(label, True, (80, 73, 65))
                screen.blit(heading, (rect.x, rect.y - 28))
                pygame.draw.rect(screen, (255, 255, 255), rect, border_radius=9)
                pygame.draw.rect(screen, (119, 186, 244) if i == active else (200, 190, 171), rect, 3 if i == active else 2, border_radius=9)
                value = fields[i] + ("|" if i == active and pygame.time.get_ticks() // 500 % 2 == 0 else "")
                content = UI_FONT.render(value or "e.g. P001", True, (75, 75, 75) if fields[i] else (175, 169, 160))
                screen.blit(content, (rect.x + 14, rect.y + 14))
            start_rect = pygame.Rect(460, 488, 280, 53)
            pygame.draw.rect(screen, (137, 216, 158), start_rect, border_radius=10)
            start_text = UI_FONT.render("START GAME", True, (48, 78, 57))
            screen.blit(start_text, start_text.get_rect(center=start_rect.center))
            if error:
                msg = SMALL_FONT.render(error, True, (190, 75, 65))
                screen.blit(msg, msg.get_rect(center=(WIDTH//2, 569)))
            help_text = SMALL_FONT.render("TAB: next field   |   ENTER: start   |   ESC: quit", True, (120, 110, 100))
            screen.blit(help_text, help_text.get_rect(center=(WIDTH//2, 610)))
            pygame.display.flip()
            clock.tick(FPS)
    finally:
        pygame.key.stop_text_input()


# =========================================================
# MAIN LOOP
# =========================================================

player_ids = ask_player_ids()
running = player_ids is not None
# Each player's ID is written into the trajectory by HumanSessionLogger.
human_logger = (
    HumanSessionLogger(Path(__file__).resolve().parents[1],
                       fire_id=player_ids[0], water_id=player_ids[1])
    if running else None
)
# The intro/timer begins after registration rather than during ID typing.
if running:
    level_start_ticks = pygame.time.get_ticks()
    start_intro()

while running:
    now = (
        pygame.time.get_ticks()
    )

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and PASS_BUTTON_RECT.collidepoint(event.pos)
            and not game_complete
            and ending_phase is None
        ):
            pass_level_for_testing()
            continue

        if event.type == pygame.KEYDOWN:
            if (
                event.key == pygame.K_p
                and not game_complete
                and ending_phase is None
            ):
                pass_level_for_testing()
                continue

            if (
                not summary_active
                and not game_complete
                and ending_phase is None
                and not level_cheer_active
                and not intro_active
                and death_state is None
                and event.key == pygame.K_r
            ):
                manual_restart_level()

            if (
                (game_complete or ending_phase == "ceremony")
                and event.key
                == pygame.K_RETURN
            ):
                current_level_number = START_LEVEL

                level = Level(
                    current_level_number
                )

                lives = MAX_LIVES

                level_deaths = 0
                total_deaths = 0

                total_completed_time = 0.0

                total_flowers_collected = 0
                total_flowers_available = 0

                game_complete = False
                summary_active = False
                level_cheer_active = False

                ending_phase = None
                ending_phase_started = 0

                death_state = None

                fireboy.teleport(
                    level.fire_spawn,
                    lock_input=True
                )

                watergirl.teleport(
                    level.water_spawn,
                    lock_input=True
                )

                reset_safe_positions()
                reset_idle_timers()

                level_start_ticks = (
                    pygame.time.get_ticks()
                )

                start_intro()

    # =====================================================
    # STATE UPDATES
    # =====================================================

    if ending_phase == "ceremony":
        # Final ending screen has NO time limit.
        # It stays active until the player presses ENTER to restart
        # or closes the game window.
        pass

    elif summary_active:
        if now >= summary_until:
            advance_level()

    elif level_cheer_active:
        if (
            now - level_cheer_started
            >= LEVEL_CHEER_TIME
        ):
            level_cheer_active = False
            finish_level()

    elif intro_active:
        if (
            now - intro_started
            >= (
                INTRO_HOLD_TIME
                + INTRO_ZOOM_TIME
            )
        ):
            intro_active = False
            reset_idle_timers()

    elif death_state is not None:
        update_death_animation(
            now
        )

    elif not game_complete:
        keys = (
            pygame.key.get_pressed()
        )

        old_fire_pos = (
            fireboy.rect.topleft
        )

        old_water_pos = (
            watergirl.rect.topleft
        )

        fire_dx = (
            fireboy.read_input(
                keys[pygame.K_LEFT],
                keys[pygame.K_RIGHT],
                keys[pygame.K_UP]
            )
        )

        water_dx = (
            watergirl.read_input(
                keys[pygame.K_a],
                keys[pygame.K_d],
                keys[pygame.K_w]
            )
        )

        fire_key_action = logged_action(keys[pygame.K_LEFT], keys[pygame.K_RIGHT], keys[pygame.K_UP])
        water_key_action = logged_action(keys[pygame.K_a], keys[pygame.K_d], keys[pygame.K_w])

        move_player_x(
            fireboy,
            fire_dx
        )

        move_player_x(
            watergirl,
            water_dx
        )

        move_player_y(
            fireboy
        )

        move_player_y(
            watergirl
        )

        update_crates()
        update_flowers(
            now
        )

        players = [
            fireboy,
            watergirl
        ]

        for button in level.buttons:
            button.update(
                players,
                level.crates
            )

        movement_by_player = {
            fireboy: fire_dx,
            watergirl: water_dx,
        }

        for lever in level.levers:
            lever.update(
                players,
                movement_by_player
            )

        for elevator in level.elevators:
            old_rect = (
                elevator.rect.copy()
            )

            dy = elevator.update(
                target_active(
                    elevator.target_id
                )
            )

            carry_with_elevator(
                elevator,
                old_rect,
                dy
            )

        for door in level.doors:
            door.update(
                target_active(
                    door.target_id
                )
            )

            resolve_door_overlap(
                door
            )

        update_exit_doors()

        fire_danger = (
            current_danger(
                fireboy
            )
        )

        water_danger = (
            current_danger(
                watergirl
            )
        )

        if fire_danger:
            start_death(
                fireboy,
                fire_danger
            )

        elif water_danger:
            start_death(
                watergirl,
                water_danger
            )

        if death_state is None:
            update_safe_positions()

            fire_ok, water_ok = (
                exits_reached()
            )

            if (
                fire_ok
                and water_ok
            ):
                start_level_cheer()

        if human_logger is not None:
            f_goal, w_goal = exits_reached()
            human_logger.record(
                level, fireboy, watergirl, level.buttons, level.levers,
                level.doors, level.elevators, level.flowers,
                old_fire_pos, old_water_pos, fire_key_action, water_key_action,
                fire_dx, water_dx, now, lives, level_deaths,
                fire_danger, water_danger, bool(f_goal and w_goal)
            )

        if (
            fireboy.rect.topleft
            != old_fire_pos
        ):
            fire_last_move = now

        if (
            watergirl.rect.topleft
            != old_water_pos
        ):
            water_last_move = now

        hint_text = ""

        if (
            now - fire_last_move
            >= HINT_TIME
        ):
            hint_text = (
                contextual_hint(
                    fireboy
                )
            )

        if (
            not hint_text
            and now - water_last_move
            >= HINT_TIME
        ):
            hint_text = (
                contextual_hint(
                    watergirl
                )
            )

    # =====================================================
    # DRAW
    # =====================================================

    if ending_phase == "ceremony":
        draw_ending_ceremony(
            now
        )

    elif intro_active:
        draw_level_intro(
            now
        )

    elif level_cheer_active:
        draw_level_cheer(
            now
        )

    else:
        render_gameplay_world(
            now
        )

        draw_ui()

        if (
            not summary_active
            and not game_complete
        ):
            if (
                pygame.time.get_ticks()
                < message_until
            ):
                draw_message_box(
                    message
                )

            elif hint_text:
                draw_message_box(
                    hint_text
                )

        if summary_active:
            draw_summary()

        elif game_complete:
            draw_final()

    if human_logger is not None:
        human_logger.capture(screen)
    pygame.display.flip()
    clock.tick(
        FPS
    )


if human_logger is not None:
    human_logger.close()
pygame.quit()