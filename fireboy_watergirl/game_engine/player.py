import pygame


class Player:
    WIDTH = 30
    HEIGHT = 42

    def __init__(self, x, y, color, name, element):
        self.rect = pygame.Rect(x, y, self.WIDTH, self.HEIGHT)
        self.pos_x = float(x)
        self.pos_y = float(y)

        self.color = color
        self.name = name
        self.element = element

        # Same movement for both characters; element is their main difference.
        self.speed = 5
        self.jump_power = -12.5
        self.gravity = 0.60
        self.max_fall_speed = 12.0

        self.vy = 0.0
        self.on_ground = False
        self.jump_held = False

        # After respawn, held input is ignored until all movement keys are released.
        self.input_locked = False

        # Temporary expression used by flower pickup.
        self.expression = "normal"
        self.expression_until = 0

    def read_input(self, left, right, jump):
        any_pressed = left or right or jump

        if self.input_locked:
            if not any_pressed:
                self.input_locked = False
                self.jump_held = False
            return 0

        dx = 0

        if left:
            dx -= self.speed

        if right:
            dx += self.speed

        if jump and not self.jump_held and self.on_ground:
            self.vy = self.jump_power
            self.on_ground = False

        self.jump_held = jump
        return dx

    def apply_gravity(self):
        self.vy = min(self.vy + self.gravity, self.max_fall_speed)

    def teleport(self, position, lock_input=True):
        self.pos_x = float(position[0])
        self.pos_y = float(position[1])

        self.rect.topleft = (
            round(self.pos_x),
            round(self.pos_y)
        )

        self.vy = 0.0
        self.on_ground = False
        self.jump_held = False
        self.input_locked = lock_input

    def celebrate(self, duration_ms=650):
        self.expression = "flower"
        self.expression_until = pygame.time.get_ticks() + duration_ms

    def _draw_normal_face(self, surface):
        r = self.rect
        eye_y = r.y + 13

        for eye_x in (r.x + 8, r.x + 20):
            pygame.draw.rect(
                surface,
                (255, 253, 248),
                (eye_x, eye_y, 4, 4)
            )

            pygame.draw.rect(
                surface,
                (91, 82, 80),
                (eye_x + 1, eye_y + 1, 2, 2)
            )

        pygame.draw.rect(
            surface,
            (255, 196, 205),
            (r.x + 4, r.y + 21, 3, 2)
        )

        pygame.draw.rect(
            surface,
            (255, 196, 205),
            (r.right - 7, r.y + 21, 3, 2)
        )

        # ":3"
        mouth_y = r.y + 27

        pygame.draw.rect(
            surface,
            (91, 82, 80),
            (r.centerx - 4, mouth_y, 2, 2)
        )

        pygame.draw.rect(
            surface,
            (91, 82, 80),
            (r.centerx - 1, mouth_y + 1, 2, 2)
        )

        pygame.draw.rect(
            surface,
            (91, 82, 80),
            (r.centerx + 2, mouth_y, 2, 2)
        )

    def _draw_happy_face(self, surface):
        """Flower pickup expression: >v<"""
        r = self.rect
        ink = (91, 82, 80)

        # >
        pygame.draw.line(
            surface,
            ink,
            (r.x + 7, r.y + 13),
            (r.x + 11, r.y + 16),
            2
        )

        pygame.draw.line(
            surface,
            ink,
            (r.x + 11, r.y + 16),
            (r.x + 7, r.y + 19),
            2
        )

        # <
        pygame.draw.line(
            surface,
            ink,
            (r.x + 23, r.y + 13),
            (r.x + 19, r.y + 16),
            2
        )

        pygame.draw.line(
            surface,
            ink,
            (r.x + 19, r.y + 16),
            (r.x + 23, r.y + 19),
            2
        )

        # v
        pygame.draw.line(
            surface,
            ink,
            (r.centerx - 4, r.y + 26),
            (r.centerx, r.y + 30),
            2
        )

        pygame.draw.line(
            surface,
            ink,
            (r.centerx, r.y + 30),
            (r.centerx + 4, r.y + 26),
            2
        )

        pygame.draw.rect(
            surface,
            (255, 187, 200),
            (r.x + 3, r.y + 22, 4, 2)
        )

        pygame.draw.rect(
            surface,
            (255, 187, 200),
            (r.right - 7, r.y + 22, 4, 2)
        )

    def draw(self, surface, now_ticks=None):
        if now_ticks is None:
            now_ticks = pygame.time.get_ticks()

        r = self.rect

        pygame.draw.rect(
            surface,
            (135, 120, 113),
            pygame.Rect(
                r.x - 2,
                r.y - 2,
                r.width + 4,
                r.height + 4
            )
        )

        pygame.draw.rect(
            surface,
            self.color,
            r
        )

        highlight = tuple(
            min(c + 35, 255)
            for c in self.color
        )

        pygame.draw.rect(
            surface,
            highlight,
            (r.x + 3, r.y + 3, r.width - 6, 3)
        )

        if (
            self.expression == "flower"
            and now_ticks < self.expression_until
        ):
            self._draw_happy_face(surface)

        else:
            self.expression = "normal"
            self._draw_normal_face(surface)

        # Pixel tuft.
        if self.element == "fire":
            pygame.draw.rect(
                surface,
                (255, 209, 119),
                (r.centerx - 4, r.y - 6, 8, 5)
            )

            pygame.draw.rect(
                surface,
                (255, 154, 112),
                (r.centerx - 2, r.y - 10, 4, 6)
            )

        else:
            pygame.draw.rect(
                surface,
                (207, 239, 255),
                (r.centerx - 4, r.y - 6, 8, 5)
            )

            pygame.draw.rect(
                surface,
                (132, 197, 248),
                (r.centerx - 2, r.y - 10, 4, 6)
            )
