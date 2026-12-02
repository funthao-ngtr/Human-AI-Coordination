import pygame


COLOR_THEMES = {
    "yellow": {"main": (250, 222, 122), "dark": (205, 174, 91)},
    "green":  {"main": (137, 216, 158), "dark": (91, 166, 111)},
    "purple": {"main": (205, 159, 236), "dark": (148, 111, 178)},
    "blue":   {"main": (119, 186, 244), "dark": (82, 139, 191)},
    "red":    {"main": (247, 128, 113), "dark": (190, 90, 80)},
    "orange": {"main": (248, 180, 116), "dark": (198, 132, 81)},
    "cyan":   {"main": (128, 220, 222), "dark": (80, 163, 166)},
}


def inferred_owner(color_name):
    if color_name == "red":
        return "fire"

    if color_name == "blue":
        return "water"

    return "any"


class Platform:
    def __init__(self, x, y, w, h=16):
        self.rect = pygame.Rect(x, y, w, h)

    def draw(self, surface):
        pygame.draw.rect(
            surface,
            (207, 191, 160),
            self.rect
        )

        pygame.draw.rect(
            surface,
            (233, 216, 181),
            (
                self.rect.x,
                self.rect.y,
                self.rect.w,
                4
            )
        )

        pygame.draw.line(
            surface,
            (171, 158, 136),
            (
                self.rect.x,
                self.rect.bottom - 1
            ),
            (
                self.rect.right,
                self.rect.bottom - 1
            ),
            2
        )


class Hazard:
    COLORS = {
        "lava": (255, 145, 105),
        "water": (116, 190, 241),
        "acid": (145, 224, 132),
    }

    def __init__(self, x, y, w, hazard_type, h=12):
        # Collision zone stays where it was so old levels do not break.
        self.rect = pygame.Rect(
            x,
            y,
            w,
            h
        )

        self.type = hazard_type

    def draw(self, surface):
        """
        Draw the elemental pool as a RECESSED basin.

        Important:
        - self.rect remains the gameplay collision zone.
        - the visible liquid is drawn mostly BELOW self.rect.bottom,
          which is normally aligned to the floor surface.
        - this makes pools visually different from raised pressure buttons.
        """
        color = self.COLORS[self.type]

        # In all current levels, hazard.bottom lines up with the floor surface.
        floor_y = self.rect.bottom

        # Dark carved basin. The sloped lips make it look cut into the floor.
        basin = [
            (self.rect.left - 7, floor_y - 2),
            (self.rect.left + 5, floor_y + 9),
            (self.rect.right - 5, floor_y + 9),
            (self.rect.right + 7, floor_y - 2),
        ]

        pygame.draw.polygon(
            surface,
            (205, 192, 169),
            basin
        )

        # Small stone lips at the two edges.
        pygame.draw.line(
            surface,
            (190, 174, 145),
            (self.rect.left - 7, floor_y - 2),
            (self.rect.left + 5, floor_y + 9),
            3
        )

        pygame.draw.line(
            surface,
            (190, 174, 145),
            (self.rect.right + 7, floor_y - 2),
            (self.rect.right - 5, floor_y + 9),
            3
        )

        # Liquid itself sits mostly BELOW the floor surface.
        liquid_rect = pygame.Rect(
            self.rect.left + 3,
            floor_y - 1,
            max(4, self.rect.width - 6),
            9
        )

        pygame.draw.rect(
            surface,
            color,
            liquid_rect
        )

        # Darker lower edge adds depth.
        darker = tuple(
            max(0, c - 55)
            for c in color
        )

        pygame.draw.rect(
            surface,
            darker,
            (
                liquid_rect.x,
                liquid_rect.bottom - 2,
                liquid_rect.w,
                2
            )
        )

        # Element-specific ripples/glow.
        if self.type == "lava":
            shine = (255, 224, 153)
        elif self.type == "water":
            shine = (219, 244, 255)
        else:
            shine = (219, 248, 185)

        for x in range(
            liquid_rect.x + 5,
            liquid_rect.right - 4,
            15
        ):
            pygame.draw.line(
                surface,
                shine,
                (x, floor_y + 2),
                (
                    min(
                        x + 7,
                        liquid_rect.right
                    ),
                    floor_y + 2
                ),
                2
            )



class PressureButton:
    """
    HOLD control.

    required_players:
      1 -> one eligible player
      2 -> both eligible players simultaneously

    allow_crate:
      stone can hold this button.
    """

    def __init__(
        self,
        control_id,
        x,
        y,
        color_name,
        target_ids,
        w=58,
        h=8,
        owner=None,
        required_players=1,
        allow_crate=False,
    ):
        self.control_id = control_id

        self.rect = pygame.Rect(
            x,
            y,
            w,
            h
        )

        self.color_name = color_name
        self.target_ids = list(
            target_ids
        )

        self.owner = (
            owner
            or inferred_owner(
                color_name
            )
        )

        self.required_players = max(
            1,
            min(
                2,
                required_players
            )
        )

        self.allow_crate = (
            allow_crate
        )

        self.active = False

    def _eligible(self, player):
        return (
            self.owner == "any"
            or player.element == self.owner
        )

    def update(
        self,
        players,
        crates
    ):
        zone = self.rect.inflate(
            0,
            8
        )

        zone.y -= 4

        touching_players = [
            player
            for player in players
            if (
                self._eligible(player)
                and zone.colliderect(
                    player.rect
                )
            )
        ]

        player_active = (
            len(touching_players)
            >= self.required_players
        )

        crate_active = (
            self.allow_crate
            and self.required_players == 1
            and any(
                zone.colliderect(
                    crate.rect
                )
                for crate in crates
            )
        )

        self.active = (
            player_active
            or crate_active
        )

    def draw(self, surface):
        theme = COLOR_THEMES[
            self.color_name
        ]

        # The outer housing stays fixed in the floor.  The TWO inner layers
        # (rear slab + top plate) move together when pressed, so the whole
        # button visibly sinks instead of only the front color changing.
        housing = pygame.Rect(
            self.rect.x - 5,
            self.rect.y - 7,
            self.rect.w + 10,
            self.rect.h + 10
        )

        pygame.draw.rect(
            surface,
            (241, 232, 215),
            housing
        )

        pygame.draw.rect(
            surface,
            (190, 177, 153),
            housing,
            2
        )

        socket = pygame.Rect(
            housing.x + 3,
            housing.y + 3,
            housing.w - 6,
            housing.h - 4
        )

        pygame.draw.rect(
            surface,
            (168, 155, 134),
            socket
        )

        press = 4 if self.active else 0

        # Rear / lower layer of the moving button cap.
        rear = pygame.Rect(
            self.rect.x - 2,
            self.rect.y - 2 + press,
            self.rect.w + 4,
            5
        )

        pygame.draw.rect(
            surface,
            theme["dark"],
            rear
        )

        # Front / upper layer.  This and `rear` translate by the same amount.
        plate = pygame.Rect(
            self.rect.x,
            self.rect.y - 6 + press,
            self.rect.w,
            6
        )

        pygame.draw.rect(
            surface,
            theme["main"],
            plate
        )

        pygame.draw.rect(
            surface,
            theme["dark"],
            plate,
            1
        )

        # Highlight disappears when fully depressed.
        if not self.active:
            pygame.draw.line(
                surface,
                (255, 245, 204),
                (plate.x + 4, plate.y + 1),
                (plate.right - 4, plate.y + 1),
                1
            )

        # Marker dots are part of the moving cap, so they also move down.
        if self.required_players == 1:
            marker_xs = [plate.centerx]
        else:
            marker_xs = [
                plate.centerx - 8,
                plate.centerx + 8
            ]

        for marker_x in marker_xs:
            pygame.draw.circle(
                surface,
                (255, 252, 242),
                (marker_x, plate.centery),
                3
            )

        if self.owner == "fire":
            pygame.draw.rect(
                surface,
                (247, 128, 113),
                (rear.x + 3, rear.bottom - 2, 9, 2)
            )
        elif self.owner == "water":
            pygame.draw.rect(
                surface,
                (119, 186, 244),
                (rear.x + 3, rear.bottom - 2, 9, 2)
            )

        if self.allow_crate:
            pygame.draw.rect(
                surface,
                (218, 209, 194),
                (rear.right - 12, rear.bottom - 3, 7, 3)
            )


class Lever:
    """
    Directional toggle:
      walk RIGHT through -> ON
      walk LEFT through  -> OFF

    Red defaults to Fireboy-only.
    Blue defaults to Watergirl-only.

    required_players=2:
      both eligible characters must walk through in the same direction.
    """

    def __init__(
        self,
        control_id,
        x,
        y,
        color_name,
        target_ids,
        owner=None,
        required_players=1,
        on_direction=1,
    ):
        self.control_id = (
            control_id
        )

        self.base_rect = pygame.Rect(
            x,
            y,
            30,
            10
        )

        self.color_name = (
            color_name
        )

        self.target_ids = list(
            target_ids
        )

        self.owner = (
            owner
            or inferred_owner(
                color_name
            )
        )

        self.required_players = max(
            1,
            min(
                2,
                required_players
            )
        )

        self.on_direction = -1 if on_direction < 0 else 1
        self.active = False
        self.direction = -self.on_direction

    def _eligible(
        self,
        player
    ):
        return (
            self.owner == "any"
            or player.element == self.owner
        )

    def update(
        self,
        players,
        movement_by_player
    ):
        zone = self.base_rect.inflate(
            30,
            34
        )

        eligible = [
            player
            for player in players
            if (
                self._eligible(player)
                and zone.colliderect(
                    player.rect
                )
            )
        ]

        if (
            len(eligible)
            < self.required_players
        ):
            return

        directions = []

        for player in eligible:
            dx = movement_by_player.get(
                player,
                0
            )

            if dx > 0:
                directions.append(1)

            elif dx < 0:
                directions.append(-1)

        if self.required_players == 1:
            if not directions:
                return

            direction = (
                directions[0]
            )

        else:
            if (
                len(directions) < 2
                or directions[0] != directions[1]
            ):
                return

            direction = (
                directions[0]
            )

        self.direction = (
            direction
        )

        self.active = (
            direction == self.on_direction
        )

    def draw(self, surface):
        theme = COLOR_THEMES[
            self.color_name
        ]

        outer = self.base_rect.inflate(
            8,
            5
        )

        pygame.draw.rect(
            surface,
            (187, 172, 145),
            outer
        )

        pygame.draw.rect(
            surface,
            theme["main"],
            self.base_rect
        )

        bx = self.base_rect.centerx
        by = self.base_rect.y

        tip = (
            bx + 12 * self.direction,
            by - 19
        )

        pygame.draw.line(
            surface,
            theme["main"],
            (bx, by),
            tip,
            4
        )

        pygame.draw.circle(
            surface,
            theme["main"],
            tip,
            4
        )

        if self.required_players == 1:
            dots = [
                outer.centerx
            ]

        else:
            dots = [
                outer.centerx - 7,
                outer.centerx + 7
            ]

        for x in dots:
            pygame.draw.circle(
                surface,
                (255, 251, 239),
                (
                    x,
                    outer.bottom - 2
                ),
                2
            )

        if self.owner == "fire":
            pygame.draw.rect(
                surface,
                (247, 128, 113),
                (
                    outer.x + 2,
                    outer.y + 2,
                    8,
                    2
                )
            )

        elif self.owner == "water":
            pygame.draw.rect(
                surface,
                (119, 186, 244),
                (
                    outer.x + 2,
                    outer.y + 2,
                    8,
                    2
                )
            )


class Door:
    """Sliding gate that retracts into the ceiling without entering the floor above.

    The panel itself moves upward, but gameplay/rendering only expose the portion
    still inside the gate's ORIGINAL doorway aperture. Anything above that aperture
    is treated as hidden inside the ceiling/wall.
    """

    def __init__(
        self,
        target_id,
        x,
        y,
        w,
        h,
        color_name,
        speed=12
    ):
        self.target_id = target_id
        self.color_name = color_name
        self.speed = speed

        self.closed_y = y
        self.open_y = y - h
        self.full_height = h
        self.width = w
        self.x = x

        # panel_y is the REAL animated panel position.
        self.panel_y = float(y)

        # rect is only the VISIBLE/COLLIDABLE portion inside the doorway.
        self.rect = pygame.Rect(x, y, w, h)

    def _sync_visible_rect(self):
        aperture_top = self.closed_y
        aperture_bottom = self.closed_y + self.full_height

        panel_top = self.panel_y
        panel_bottom = self.panel_y + self.full_height

        visible_top = max(aperture_top, panel_top)
        visible_bottom = min(aperture_bottom, panel_bottom)
        visible_h = max(0, int(round(visible_bottom - visible_top)))

        self.rect.x = self.x
        self.rect.y = int(round(visible_top))
        self.rect.w = self.width
        self.rect.h = visible_h

    def update(self, should_open):
        old_panel_y = self.panel_y
        target_y = self.open_y if should_open else self.closed_y

        if self.panel_y < target_y:
            self.panel_y = min(self.panel_y + self.speed, target_y)
        elif self.panel_y > target_y:
            self.panel_y = max(self.panel_y - self.speed, target_y)

        self._sync_visible_rect()
        return int(round(self.panel_y - old_panel_y))

    def draw(self, surface):
        # Fully retracted = completely hidden in the ceiling.
        if self.rect.height <= 0:
            return

        theme = COLOR_THEMES[self.color_name]

        frame = self.rect.inflate(6, 0)
        pygame.draw.rect(surface, (180, 161, 131), frame)
        pygame.draw.rect(surface, theme["dark"], self.rect)

        inner = self.rect.inflate(-8, 0)
        if inner.width > 0 and inner.height > 0:
            pygame.draw.rect(surface, theme["main"], inner)

            # Horizontal slats stay inside the visible clipped portion only.
            for y in range(self.rect.y + 10, self.rect.bottom - 4, 18):
                pygame.draw.rect(
                    surface,
                    (247, 225, 177),
                    (
                        inner.x + 3,
                        y,
                        max(2, inner.w - 6),
                        3
                    )
                )


class Elevator:
    def __init__(
        self,
        target_id,
        x,
        start_y,
        end_y,
        w=76,
        h=12,
        color_name="purple",
        speed=3,
    ):
        self.target_id = (
            target_id
        )

        self.rect = pygame.Rect(
            x,
            start_y,
            w,
            h
        )

        self.start_y = start_y
        self.end_y = end_y
        self.color_name = color_name
        self.speed = speed

    def update(
        self,
        active
    ):
        old_y = self.rect.y

        target = (
            self.end_y
            if active
            else self.start_y
        )

        if self.rect.y < target:
            self.rect.y = min(
                self.rect.y + self.speed,
                target
            )

        elif self.rect.y > target:
            self.rect.y = max(
                self.rect.y - self.speed,
                target
            )

        return (
            self.rect.y
            - old_y
        )

    def draw(
        self,
        surface
    ):
        theme = COLOR_THEMES[
            self.color_name
        ]

        pygame.draw.rect(
            surface,
            (238, 231, 218),
            self.rect.inflate(6, 4)
        )

        pygame.draw.rect(
            surface,
            theme["main"],
            self.rect
        )

        pygame.draw.rect(
            surface,
            theme["dark"],
            self.rect,
            2
        )


class StoneCrate:
    def __init__(
        self,
        x,
        y,
        size=34
    ):
        self.rect = pygame.Rect(
            x,
            y,
            size,
            size
        )

        self.vy = 0.0
        self.on_ground = False

    def draw(
        self,
        surface
    ):
        pygame.draw.rect(
            surface,
            (168, 158, 143),
            self.rect
        )

        pygame.draw.rect(
            surface,
            (216, 207, 190),
            self.rect.inflate(-4, -4)
        )

        pygame.draw.rect(
            surface,
            (244, 237, 223),
            self.rect.inflate(-12, -12)
        )

        for px, py in (
            (
                self.rect.x + 5,
                self.rect.y + 5
            ),
            (
                self.rect.right - 7,
                self.rect.y + 5
            ),
            (
                self.rect.x + 5,
                self.rect.bottom - 7
            ),
            (
                self.rect.right - 7,
                self.rect.bottom - 7
            ),
        ):
            pygame.draw.rect(
                surface,
                (249, 218, 123),
                (
                    px,
                    py,
                    3,
                    3
                )
            )


class Flower:
    EFFECT_MS = 650

    def __init__(
        self,
        x,
        y,
        owner
    ):
        self.rect = pygame.Rect(
            x,
            y,
            18,
            18
        )

        self.owner = owner
        self.collected = False
        self.collected_at = None

    def try_collect(
        self,
        player,
        now_ticks
    ):
        if (
            self.collected
            or player.element != self.owner
        ):
            return False

        # Use a slightly forgiving pickup zone while keeping the flower
        # visually 18x18.  This avoids pixel-perfect misses when the player
        # follows the intended jump arc over a hazard.
        pickup_rect = self.rect.inflate(
            20,
            20
        )

        if pickup_rect.colliderect(
            player.rect
        ):
            self.collected = True
            self.collected_at = (
                now_ticks
            )
            return True

        return False

    def draw(
        self,
        surface,
        now_ticks
    ):
        cx = self.rect.centerx
        cy = self.rect.centery

        petal = (
            (247, 128, 118)
            if self.owner == "fire"
            else (116, 187, 244)
        )

        center = (
            255,
            220,
            81
        )

        if not self.collected:
            # Flower head only.
            pygame.draw.circle(
                surface,
                petal,
                (cx, cy - 4),
                4
            )

            pygame.draw.circle(
                surface,
                petal,
                (cx - 4, cy),
                4
            )

            pygame.draw.circle(
                surface,
                petal,
                (cx + 4, cy),
                4
            )

            pygame.draw.circle(
                surface,
                petal,
                (cx, cy + 4),
                4
            )

            pygame.draw.circle(
                surface,
                center,
                (cx, cy),
                3
            )

            return

        if self.collected_at is None:
            return

        elapsed = (
            now_ticks
            - self.collected_at
        )

        if elapsed >= self.EFFECT_MS:
            return

        t = (
            elapsed
            / self.EFFECT_MS
        )

        distance = int(
            7
            + 18 * t
        )

        size = max(
            1,
            4 - int(3 * t)
        )

        for dx, dy in (
            (0, -1),
            (-1, 0),
            (1, 0),
            (0, 1)
        ):
            px = (
                cx
                + dx * distance
            )

            py = (
                cy
                + dy * distance
            )

            pygame.draw.rect(
                surface,
                petal,
                (
                    px - size,
                    py - size,
                    size * 2,
                    size * 2
                )
            )

        pygame.draw.circle(
            surface,
            center,
            (cx, cy),
            max(
                1,
                5 - int(4 * t)
            )
        )


class ExitDoor:
    """
    Animated destination door.

    The colored door LEAF has a fixed size and physically slides upward
    inside the frame. This is different from the previous version where
    the panel only appeared to shrink.

    A character is counted as finished only when:
    - it is fully inside the matching frame, and
    - the door has almost fully slid upward.
    """

    def __init__(
        self,
        x,
        y,
        element,
        w=62,
        h=78
    ):
        self.rect = pygame.Rect(
            x,
            y,
            w,
            h
        )

        self.element = element

        # 0.0 = shut, 1.0 = fully slid upward.
        self.open_progress = 0.0

        # Visible but snappy.
        self.open_speed = 0.070
        self.close_speed = 0.055

    def trigger_rect(self):
        # Start opening just before the player is completely inside.
        return self.rect.inflate(
            24,
            8
        )

    def update(
        self,
        matching_player_rect
    ):
        should_open = (
            matching_player_rect is not None
            and self.trigger_rect().colliderect(
                matching_player_rect
            )
        )

        if should_open:
            self.open_progress = min(
                1.0,
                self.open_progress
                + self.open_speed
            )
        else:
            self.open_progress = max(
                0.0,
                self.open_progress
                - self.close_speed
            )

    def is_open(self):
        """Return True once the colored leaf has essentially cleared the doorway.

        Reaching the matching doorway is enough to finish that character's side;
        the player no longer has to stand centered inside the frame.
        """
        return self.open_progress >= 0.92

    def is_player_inside(
        self,
        player_rect
    ):
        # Kept for compatibility with older code, but completion now depends
        # only on the door being open.
        return self.is_open()

    def draw(
        self,
        surface,
        active=False
    ):
        main = (
            (247, 126, 108)
            if self.element == "fire"
            else (116, 180, 242)
        )

        dark = (
            (190, 90, 80)
            if self.element == "fire"
            else (82, 139, 191)
        )

        glow = (
            (255, 174, 147)
            if self.element == "fire"
            else (166, 217, 250)
        )

        # -------------------------------------------------------------
        # Outer frame stays fixed.
        # -------------------------------------------------------------
        pygame.draw.rect(
            surface,
            dark,
            self.rect
        )

        inner = self.rect.inflate(
            -7,
            -7
        )

        # Dark interior behind the moving door.
        pygame.draw.rect(
            surface,
            (136, 123, 115),
            inner
        )

        # Interior glow becomes visible as the door rises.
        if self.open_progress > 0:
            glow_alpha_amount = int(
                70
                + 120 * self.open_progress
            )

            # No alpha surface needed; progressively brighten the interior.
            glow_color = tuple(
                min(
                    255,
                    int(
                        20
                        + (channel - 20)
                        * self.open_progress
                        * 0.65
                    )
                )
                for channel in glow
            )

            pygame.draw.rect(
                surface,
                glow_color,
                inner.inflate(-5, -5)
            )

        # -------------------------------------------------------------
        # TRUE SLIDING LEAF
        # -------------------------------------------------------------
        leaf = pygame.Rect(
            inner.x,
            inner.y
            - int(
                inner.height
                * self.open_progress
            ),
            inner.width,
            inner.height
        )

        # Clip to the doorway so the leaf visibly moves UP and disappears
        # above the frame instead of shrinking.
        old_clip = surface.get_clip()

        surface.set_clip(
            inner
        )

        pygame.draw.rect(
            surface,
            main,
            leaf
        )

        # Moving highlight.
        pygame.draw.rect(
            surface,
            (252, 232, 198),
            (
                leaf.x + 7,
                leaf.y + 7,
                max(
                    4,
                    leaf.width - 14
                ),
                4
            )
        )

        # Keyhole rides upward with the leaf.
        pygame.draw.rect(
            surface,
            (91, 82, 80),
            (
                leaf.centerx - 2,
                leaf.y + leaf.height // 2 + 5,
                4,
                9
            )
        )

        surface.set_clip(
            old_clip
        )

        # -------------------------------------------------------------
        # Frame lips are drawn LAST so the moving leaf appears behind them.
        # -------------------------------------------------------------
        pygame.draw.rect(
            surface,
            dark,
            (
                self.rect.x,
                self.rect.y,
                self.rect.w,
                5
            )
        )

        pygame.draw.rect(
            surface,
            dark,
            (
                self.rect.x,
                self.rect.y,
                5,
                self.rect.h
            )
        )

        pygame.draw.rect(
            surface,
            dark,
            (
                self.rect.right - 5,
                self.rect.y,
                5,
                self.rect.h
            )
        )

        # Tiny sparkle only after the character is fully accepted by the door.
        if active:
            pygame.draw.circle(
                surface,
                (255, 239, 190),
                (
                    self.rect.centerx,
                    self.rect.y + 10
                ),
                4
            )
