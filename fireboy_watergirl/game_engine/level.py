from .objects import (
    Platform,
    Hazard,
    PressureButton,
    Lever,
    Door,
    Elevator,
    StoneCrate,
    Flower,
    ExitDoor,
)


# New runtime ID -> original map ID. Held-out maps are last.
ORIGINAL_MAP_IDS = (2, 3, 6, 8, 1, 7, 11, 15, 12, 14)
TOTAL_LEVELS = len(ORIGINAL_MAP_IDS)
TRAIN_LEVELS = tuple(range(1, 9))
TEST_LEVELS = (9, 10)
DIFFICULTIES = ("EASY", "EASY", "NORMAL", "NORMAL", "HARD", "HARD", "HARD", "HARD", "HARD", "SUPREME")


# ------------------------------------------------------------------
# Reference maps adapted from ctallum/MagmaBoy-and-HydroGirl-Game.
# Only the MAP GEOMETRY is reused here. Rendering/UI/players/objects
# remain the ones from this project.
#
# Legend:
#   # = solid temple block
#   . = empty space
#   L = lava
#   W = water
#   A = acid / green goo
# ------------------------------------------------------------------
REFERENCE_MAPS = {
    1: (
        "##################################",
        "#................................#",
        "#................................#",
        "#................................#",
        "#................................#",
        "################AAAA########.....#",
        "############################.....#",
        "#................................#",
        "#................................#",
        "#.............................####",
        "#.............................####",
        "#.....############################",
        "#.....############################",
        "#................................#",
        "#................................#",
        "####.............................#",
        "####.............................#",
        "#######AAAA#####AAAA########.....#",
        "############################.....#",
        "#................................#",
        "#................................#",
        "#.............................####",
        "#.............................####",
        "##########WWWW####LLLL############",
        "##################################",
    ),
    2: (
        "##################################",
        "#................................#",
        "#................................#",
        "#................................#",
        "#................................#",
        "#.....#WWWW#.......########......#",
        "#.....######...##..########......#",
        "###............##............##..#",
        "###..........................##..#",
        "#................................#",
        "#WWWW##..........................#",
        "#######...#WWWW#........###LLLL###",
        "#.........######........##########",
        "#................................#",
        "#................................#",
        "#..................##............#",
        "#..................##............#",
        "#.........##...######............#",
        "#.........##...######............#",
        "#....##.................#LLLL#####",
        "#....##.................##########",
        "#................................#",
        "#................................#",
        "####AAAAAAAAAAAAAAAAAAAAAAAAAAAAA#",
        "##################################",
    ),
    3: (
        "##################################",
        "#......####............####......#",
        "#......####............####......#",
        "#......####............####......#",
        "#......####............####......#",
        "#......####...##AA##...####......#",
        "#...#######...######...#######...#",
        "#...#######.....##.....#######...#",
        "#......####.....##.....####......#",
        "#......######...##...######......#",
        "####...######...##...######...####",
        "####............##............####",
        "#...............##...............#",
        "#.............######.............#",
        "#...####LL#...######...#WW####...#",
        "#...#######.....##.....#######...#",
        "#......####.....##.....####......#",
        "#......######...##...######......#",
        "####...######...##...######...####",
        "####...####.....##.....####...####",
        "#......####.....##.....####......#",
        "#.............######.............#",
        "#...##........######........##...#",
        "##################################",
        "##################################",
    ),
}


class Level:
    """
    v6.8 level set.

    The layouts are intentionally NOT fifteen left-to-right staircases.
    They use a small set of Fireboy & Watergirl-style level-design patterns:

    - split routes
    - remote mechanisms
    - backtracking / loop-back routes
    - vertical shafts
    - wide multi-floor chambers
    - elemental detours
    - optional flower branches
    - exits placed far apart on selected levels
    - stone used only when it creates a real logistics puzzle

    World size may exceed the 1200x700 window; the camera scrolls through it.
    """

    def __init__(self, number):
        if not isinstance(number, int) or not 1 <= number <= TOTAL_LEVELS:
            raise ValueError(f"Level must be 1..{TOTAL_LEVELS}")
        self.number = number
        self.original_map_id = ORIGINAL_MAP_IDS[number - 1]
        self.split = "train" if number in TRAIN_LEVELS else "test"
        self.width = 1200
        self.height = 700
        self.ground_y = 620

        self.name = ""
        self.difficulty = "NORMAL"

        self.fire_spawn = (60, self.ground_y - 42)
        self.water_spawn = (105, self.ground_y - 42)

        self.platforms = []
        self.hazards = []
        self.buttons = []
        self.levers = []
        self.doors = []
        self.elevators = []
        self.crates = []
        self.flowers = []
        self.exits = []

        # target_id -> "any" / "all"
        self.target_modes = {}

        builder = getattr(self, f"_revised_{self.original_map_id}", None)
        (builder or getattr(self, f"_build_{self.original_map_id}"))()
        self.difficulty = DIFFICULTIES[number - 1]

        # Add one collectible above every small helper ledge used between
        # floors. This is global for Levels 1-15, so new helper steps also
        # automatically receive a flower. Existing nearby flowers are kept
        # and never duplicated.
        self._add_helper_step_flowers()

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _add_helper_step_flowers(self):
        """Place a flower above each small transition ledge.

        Helper ledges in this project are the short platforms (<= 150 px)
        used to bridge the ~200 px vertical gap between main floors. A flower
        is centered slightly above the ledge so it lies on the player's jump
        / landing path rather than requiring pixel-perfect collection.
        """
        helper_steps = [
            platform
            for platform in self.platforms
            if platform.rect.width <= 150
            and platform.rect.height <= 20
        ]

        # Stable ordering makes the red/blue alternation predictable.
        helper_steps.sort(
            key=lambda platform: (platform.rect.y, platform.rect.x)
        )

        added_index = 0

        for platform in helper_steps:
            flower_x = platform.rect.centerx - 9
            flower_y = platform.rect.y - 58

            # Do not add another flower when a manually placed flower already
            # rewards this exact helper ledge.
            already_has_flower = any(
                abs(flower.rect.centerx - platform.rect.centerx) <= 65
                and abs(flower.rect.centery - (platform.rect.y - 49)) <= 70
                for flower in self.flowers
            )

            if already_has_flower:
                continue

            owner = (
                "fire"
                if (self.number + added_index) % 2 == 0
                else "water"
            )

            self.flowers.append(
                Flower(flower_x, flower_y, owner)
            )
            added_index += 1

    def add_gate(self, target_id, x, floor_y, color_name, height=155):
        """
        Gate height is only slightly above the player's maximum jump height.
        It blocks jumping without becoming a giant wall.
        """
        self.doors.append(
            Door(
                target_id,
                x,
                floor_y - height,
                30,
                height,
                color_name,
            )
        )

    def add_exits(self, fire_x, water_x, floor_y):
        y = floor_y - 78
        self.exits = [
            ExitDoor(fire_x, y, "fire"),
            ExitDoor(water_x, y, "water"),
        ]


    # ------------------------------------------------------------------
    # Reference-map inspired layouts
    # ------------------------------------------------------------------

    def _setup_reference_world(self, width, height, ground_y):
        """Reset a larger scrolling world used by the reference-inspired maps.

        These levels copy the *route ideas* from the reference game, not its
        individual 16 px tiles.  Keeping only meaningful walkable surfaces
        avoids the wall/slab clutter from the earlier automatic conversion.
        """
        self.width = width
        self.height = height
        self.ground_y = ground_y

        self.platforms = []
        self.hazards = []
        self.buttons = []
        self.levers = []
        self.doors = []
        self.elevators = []
        self.crates = []
        self.flowers = []
        self.exits = []
        self.target_modes = {}

    def _step(self, x, y, w=125):
        """Small helper ledge used only where a vertical transition needs it."""
        self.platforms.append(Platform(x, y, w, 14))

    # ==================================================================
    # LEVEL 1 — REFERENCE TEMPLE I
    # ==================================================================

    def _build_1(self):
        self.name = "Reference Temple I"
        self.difficulty = "EASY"
        self._setup_reference_world(1650, 1080, 1015)

        # All three corridors leave enough headroom for the CURRENT player:
        # player height = 42 px, jump apex ~= 124 px.
        # Floor spacing = 205-210 px, so a full jump does not hit the ceiling.
        low_y = 810
        mid_y = 600
        top_y = 390

        self.fire_spawn = (90, self.ground_y - 42)
        self.water_spawn = (145, self.ground_y - 42)

        self.platforms = [
            Platform(220, low_y, 1070, 14),
            Platform(170, mid_y, 1150, 14),
            Platform(300, top_y, 1080, 14),

            # ONE helper ledge per vertical transition.
            # Each ledge is outside the destination floor footprint so the
            # player's head cannot hit the underside while climbing.
            Platform(1370, 910, 120, 14),  # ground -> low
            Platform(0, 705, 100, 14),     # low -> mid
            Platform(60, 495, 130, 14),    # mid -> top (outside left edge)
        ]

        self.hazards = [
            Hazard(545, self.ground_y - 12, 120, "water"),
            Hazard(870, self.ground_y - 12, 120, "lava"),
            Hazard(610, low_y - 12, 110, "acid"),
            Hazard(760, mid_y - 12, 110, "acid"),
        ]

        # Relay puzzle is on the SAME floor as the gate.
        # Player A holds the plate before the gate, Player B crosses and
        # stands on the plate after the gate, then Player A can cross too.
        self.buttons = [
            PressureButton(
                "REF1_FRONT_PLATE", 930, top_y - 8,
                "yellow", ["REF1_GATE"]
            ),
            PressureButton(
                "REF1_BACK_PLATE", 1120, top_y - 8,
                "yellow", ["REF1_GATE"]
            ),
        ]
        self.add_gate("REF1_GATE", 1040, top_y, "yellow", 135)

        # Put flowers on the real jump trajectory.
        # Red/fire flower above WATER; blue/water flower above LAVA.
        self.flowers = [
            Flower(596, self.ground_y - 140, "fire"),
            Flower(921, self.ground_y - 140, "water"),

            # Acid must be jumped by both players, so place one flower for
            # each character near the apex region above each acid pool.
            Flower(640, low_y - 128, "fire"),
            Flower(673, low_y - 128, "water"),
            Flower(790, mid_y - 128, "fire"),
            Flower(823, mid_y - 128, "water"),
        ]

        self.add_exits(1210, 1290, top_y)

    # ==================================================================
    # LEVEL 2 — REFERENCE TEMPLE II
    # ==================================================================

    def _build_2(self):
        self.name = "Reference Temple II"
        self.difficulty = "NORMAL"
        self._setup_reference_world(1800, 1260, 1195)

        low_y = 985
        mid_y = 775
        upper_y = 565
        top_y = 355

        self.fire_spawn = (105, self.ground_y - 42)
        self.water_spawn = (160, self.ground_y - 42)

        # One meaningful transition ledge per floor. Every full corridor is
        # 210 px apart, comfortably above the 166 px full-jump headroom need.
        self.platforms = [
            Platform(260, low_y, 1280, 14),
            Platform(180, mid_y, 1270, 14),
            Platform(330, upper_y, 1220, 14),
            Platform(250, top_y, 1250, 14),

            Platform(1580, 1090, 120, 14),  # ground -> low, outside right edge
            Platform(80, 880, 100, 14),     # low -> mid, outside left edge
            Platform(1570, 670, 110, 14),   # mid -> upper, outside right edge
            Platform(130, 460, 100, 14),    # upper -> top, outside left edge
        ]

        self.hazards = [
            Hazard(470, self.ground_y - 12, 110, "acid"),
            Hazard(430, low_y - 12, 110, "water"),
            Hazard(1190, low_y - 12, 110, "lava"),
            Hazard(650, mid_y - 12, 110, "water"),
            Hazard(1080, upper_y - 12, 110, "lava"),
        ]

        # Flowers are rewards for jumping the pools, not random decorations.
        self.flowers = [
            Flower(495, self.ground_y - 138, "fire"),
            Flower(530, self.ground_y - 138, "water"),
            Flower(476, low_y - 140, "fire"),
            Flower(1236, low_y - 140, "water"),
            Flower(696, mid_y - 140, "fire"),
            Flower(1126, upper_y - 140, "water"),
        ]

        self.add_exits(1030, 1210, top_y)

    # ==================================================================
    # LEVEL 3 — REFERENCE TEMPLE III
    # ==================================================================

    def _build_3(self):
        self.name = "Reference Temple III"
        self.difficulty = "HARD"
        self._setup_reference_world(1850, 1300, 1235)

        low_y = 1025
        mid_y = 815
        upper_y = 605
        top_y = 395

        # Mirrored starts, but kept within one 1200 px camera span.
        self.fire_spawn = (1300, self.ground_y - 42)
        self.water_spawn = (400, self.ground_y - 42)

        self.platforms = [
            Platform(180, low_y, 580, 14),
            Platform(1090, low_y, 580, 14),
            Platform(300, mid_y, 520, 14),
            Platform(1030, mid_y, 520, 14),
            Platform(180, upper_y, 600, 14),
            Platform(1070, upper_y, 600, 14),
            Platform(430, top_y, 990, 14),

            # One outside-edge ledge for each mirrored ascent.
            Platform(60, 1130, 100, 14),
            Platform(1690, 1130, 100, 14),
            Platform(180, 920, 100, 14),
            Platform(1550, 920, 100, 14),
            Platform(80, 710, 100, 14),
            Platform(1675, 710, 100, 14),
            Platform(310, 500, 100, 14),
            Platform(1440, 500, 100, 14),
        ]

        self.hazards = [
            Hazard(850, self.ground_y - 12, 120, "acid"),
            Hazard(490, low_y - 12, 105, "lava"),
            Hazard(1260, low_y - 12, 105, "water"),
            Hazard(500, upper_y - 12, 105, "lava"),
            Hazard(1240, upper_y - 12, 105, "water"),
        ]

        self.flowers = [
            Flower(875, self.ground_y - 138, "fire"),
            Flower(925, self.ground_y - 138, "water"),
            Flower(533, low_y - 140, "water"),
            Flower(1303, low_y - 140, "fire"),
            Flower(543, upper_y - 140, "water"),
            Flower(1283, upper_y - 140, "fire"),
        ]

        self.add_exits(650, 1170, top_y)

    # ==================================================================
    # LEVEL 4 — STONE ALCOVE
    # ==================================================================


    # ==================================================================
    # LEVEL 5 — CROSSED FLOORS
    # ==================================================================


    # ==================================================================
    # LEVEL 6 — MIRROR CHAMBERS
    # ==================================================================

    def _build_6(self):
        self.name = "Mirror Chambers"
        self.difficulty = "HARD"
        self._setup_reference_world(1700, 1200, 1135)

        low_y = 925
        mid_y = 715
        top_y = 505

        self.fire_spawn = (190, self.ground_y - 42)
        self.water_spawn = (1420, self.ground_y - 42)

        self.platforms = [
            Platform(180, low_y, 520, 14),
            Platform(1000, low_y, 520, 14),
            Platform(300, mid_y, 500, 14),
            Platform(900, mid_y, 500, 14),
            Platform(300, top_y, 1100, 14),

            Platform(60, 1030, 100, 14),
            Platform(1540, 1030, 100, 14),
            Platform(180, 820, 100, 14),
            Platform(1400, 820, 100, 14),
            Platform(180, 610, 100, 14),
            Platform(1400, 610, 100, 14),
        ]

        # Toggle levers avoid the old hold-button deadlock. Each side opens the
        # gate that leads from its outside chamber into the shared center.
        self.levers = [
            Lever("L6_LEFT", 480, mid_y - 10, "red", ["L6_LEFT_GATE"], owner="fire"),
            Lever("L6_RIGHT", 1180, mid_y - 10, "blue", ["L6_RIGHT_GATE"], owner="water"),
        ]
        self.add_gate("L6_LEFT_GATE", 650, top_y, "red", 145)
        self.add_gate("L6_RIGHT_GATE", 1050, top_y, "blue", 145)

        self.hazards = [
            Hazard(430, low_y - 12, 105, "lava"),
            Hazard(1160, low_y - 12, 105, "water"),
            Hazard(790, self.ground_y - 12, 105, "acid"),
        ]
        self.flowers = [
            Flower(473, low_y - 140, "water"),
            Flower(1203, low_y - 140, "fire"),
            Flower(815, self.ground_y - 138, "fire"),
            Flower(850, self.ground_y - 138, "water"),
        ]

        # Both exits are inside the shared center, behind their respective gates.
        self.add_exits(820, 900, top_y)

    # ==================================================================
    # LEVEL 7 — LOOPBACK TEMPLE
    # ==================================================================

    def _build_7(self):
        self.name = "Loopback Temple"
        self.difficulty = "HARD"
        self._setup_reference_world(1750, 1200, 1135)

        low_y = 925
        mid_y = 715
        top_y = 505

        self.fire_spawn = (90, self.ground_y - 42)
        self.water_spawn = (145, self.ground_y - 42)

        self.platforms = [
            Platform(250, low_y, 1250, 14),
            Platform(250, mid_y, 1250, 14),
            Platform(300, top_y, 1200, 14),
            Platform(1530, 1030, 100, 14),  # right
            Platform(130, 820, 100, 14),    # left
            Platform(1520, 610, 100, 14),   # right
        ]

        self.buttons = [
            PressureButton("L7_PRE", 700, mid_y - 8, "green", ["L7_MID_GATE"]),
            PressureButton("L7_POST", 1050, mid_y - 8, "green", ["L7_MID_GATE"]),
        ]
        self.add_gate("L7_MID_GATE", 900, mid_y, "green", 145)

        self.levers = [
            Lever("L7_TOP", 1250, top_y - 10, "orange", ["L7_FINAL"]),
        ]
        self.add_gate("L7_FINAL", 800, top_y, "orange", 145)

        self.hazards = [
            Hazard(520, low_y - 12, 105, "water"),
            Hazard(1120, low_y - 12, 105, "lava"),
            Hazard(1320, mid_y - 12, 105, "acid"),
        ]
        self.flowers = [
            Flower(563, low_y - 140, "fire"),
            Flower(1163, low_y - 140, "water"),
            Flower(1345, mid_y - 138, "fire"),
            Flower(1380, mid_y - 138, "water"),
        ]

        self.add_exits(480, 640, top_y)

    # ==================================================================
    # LEVEL 8 — RESERVOIR SPLIT
    # ==================================================================

    def _build_8(self):
        self.name = "Reservoir Split"
        self.difficulty = "HARD"
        self._setup_reference_world(1700, 1150, 1085)

        mid_y = 875
        top_y = 665

        self.fire_spawn = (90, self.ground_y - 42)
        self.water_spawn = (145, self.ground_y - 42)

        self.hazards = [
            Hazard(260, self.ground_y - 12, 115, "lava"),
            Hazard(490, self.ground_y - 12, 115, "water"),
            Hazard(720, self.ground_y - 12, 100, "acid"),
            Hazard(520, mid_y - 12, 105, "water"),
            Hazard(1080, mid_y - 12, 105, "lava"),
        ]

        # Each character must cross its safe element lane to toggle its lever.
        self.levers = [
            Lever("L8_FIRE", 300, self.ground_y - 10, "red", ["L8_GATE"], owner="fire"),
            Lever("L8_WATER", 530, self.ground_y - 10, "blue", ["L8_GATE"], owner="water"),
        ]
        self.target_modes["L8_GATE"] = "all"
        self.add_gate("L8_GATE", 930, self.ground_y, "cyan", 160)

        self.platforms = [
            Platform(250, mid_y, 1200, 14),
            Platform(250, top_y, 1200, 14),
            Platform(1470, 980, 110, 14),
            Platform(130, 770, 100, 14),
        ]

        self.flowers = [
            Flower(303, self.ground_y - 140, "water"),
            Flower(533, self.ground_y - 140, "fire"),
            Flower(745, self.ground_y - 138, "fire"),
            Flower(780, self.ground_y - 138, "water"),
            Flower(563, mid_y - 140, "fire"),
            Flower(1123, mid_y - 140, "water"),
        ]

        self.add_exits(700, 1180, top_y)

    # ==================================================================
    # LEVEL 9 — CARGO CIRCUIT
    # ==================================================================

    # ==================================================================
    # LEVEL 10 — TWIN TOWERS
    # ==================================================================

    # ==================================================================
    # LEVEL 11 — CENTRAL LIFT
    # ==================================================================

    def _build_11(self):
        self.name = "Central Lift"
        self.difficulty = "HARD"
        self._setup_reference_world(1700, 1150, 1085)

        mid_y = 875
        top_y = 665

        self.fire_spawn = (260, self.ground_y - 42)
        self.water_spawn = (330, self.ground_y - 42)

        # Two lift levers: bottom player can send the lift up, top player can
        # send it back down for the second player.
        self.levers = [
            Lever("L11_LIFT_LOW", 720, self.ground_y - 10, "purple", ["L11_ELEVATOR"]),
            Lever("L11_LIFT_HIGH", 990, mid_y - 10, "purple", ["L11_ELEVATOR"]),
        ]
        self.elevators = [
            Elevator(
                "L11_ELEVATOR", 805, self.ground_y - 12,
                mid_y - 12, 90, color_name="purple", speed=9,
            ),
        ]

        # Split the middle floor so the elevator can pass through a clear shaft.
        self.platforms = [
            Platform(300, mid_y, 460, 14),
            Platform(940, mid_y, 460, 14),
            Platform(300, top_y, 1100, 14),
            Platform(180, 770, 100, 14),  # mid -> top, outside left edge
        ]

        # Relay is on the same top floor as the gate.
        self.buttons = [
            PressureButton("L11_PRE", 820, top_y - 8, "green", ["L11_TOP_GATE"]),
            PressureButton("L11_POST", 1180, top_y - 8, "green", ["L11_TOP_GATE"]),
        ]
        self.add_gate("L11_TOP_GATE", 1000, top_y, "green", 145)

        self.hazards = [
            Hazard(520, mid_y - 12, 105, "water"),
            Hazard(1250, mid_y - 12, 105, "lava"),
        ]
        self.flowers = [
            Flower(563, mid_y - 140, "fire"),
            Flower(1293, mid_y - 140, "water"),
            # Reward the helper step used to reach the top corridor.
            Flower(212, 725, "water"),
        ]

        self.add_exits(1260, 1360, top_y)

    # ==================================================================
    # LEVEL 12 — COLOR NETWORK
    # ==================================================================

    def _build_12(self):
        self.name = "Color Network"
        self.difficulty = "HARD"
        self._setup_reference_world(1800, 1250, 1185)

        low_y = 975
        mid_y = 765
        top_y = 555

        self.fire_spawn = (90, self.ground_y - 42)
        self.water_spawn = (145, self.ground_y - 42)

        self.platforms = [
            Platform(250, low_y, 1300, 14),
            Platform(250, mid_y, 1300, 14),
            Platform(250, top_y, 1300, 14),
            Platform(1570, 1080, 100, 14),
            Platform(130, 870, 100, 14),
            Platform(1570, 660, 100, 14),
        ]

        self.levers = [
            Lever("L12_GREEN", 1200, low_y - 10, "green", ["L12_GREEN_GATE"]),
            Lever("L12_PURPLE", 550, mid_y - 10, "purple", ["L12_PURPLE_GATE"]),
        ]
        self.add_gate("L12_GREEN_GATE", 820, low_y, "green", 145)
        self.add_gate("L12_PURPLE_GATE", 900, mid_y, "purple", 145)

        # Final orange gate uses a real pre/post relay. Arrival is from the right.
        self.buttons = [
            PressureButton("L12_ORANGE_PRE", 1160, top_y - 8, "orange", ["L12_ORANGE_GATE"]),
            PressureButton("L12_ORANGE_POST", 690, top_y - 8, "orange", ["L12_ORANGE_GATE"]),
        ]
        self.add_gate("L12_ORANGE_GATE", 900, top_y, "orange", 145)

        self.hazards = [
            Hazard(500, low_y - 12, 105, "water"),
            Hazard(1160, low_y - 12, 105, "lava"),
            Hazard(1320, mid_y - 12, 105, "acid"),
        ]
        self.flowers = [
            Flower(543, low_y - 140, "fire"),
            Flower(1203, low_y - 140, "water"),
            Flower(1345, mid_y - 138, "fire"),
            Flower(1380, mid_y - 138, "water"),
        ]

        self.add_exits(430, 530, top_y)

    # ==================================================================
    # LEVEL 13 — SUPREME LOOP LABYRINTH
    # ==================================================================

    # ==================================================================
    # LEVEL 14 — SUPREME CROSS TEMPLE
    # ==================================================================

    def _build_14(self):
        self.name = "Supreme Cross Temple"
        self.difficulty = "SUPREME"
        self._setup_reference_world(1800, 1250, 1185)

        mid_y = 975
        top_y = 765
        final_y = 555

        self.fire_spawn = (90, self.ground_y - 42)
        self.water_spawn = (145, self.ground_y - 42)

        self.hazards = [
            Hazard(260, self.ground_y - 12, 100, "lava"),
            Hazard(500, self.ground_y - 12, 100, "water"),
            Hazard(740, self.ground_y - 12, 90, "acid"),
        ]
        self.levers = [
            Lever("L14_FIRE", 300, self.ground_y - 10, "red", ["L14_CENTER_GATE"], owner="fire"),
            Lever("L14_WATER", 540, self.ground_y - 10, "blue", ["L14_CENTER_GATE"], owner="water"),
            Lever("L14_LIFT_LOW", 980, self.ground_y - 10, "purple", ["L14_ELEVATOR"]),
            Lever("L14_LIFT_HIGH", 1250, mid_y - 10, "purple", ["L14_ELEVATOR"]),
        ]
        self.target_modes["L14_CENTER_GATE"] = "all"
        self.add_gate("L14_CENTER_GATE", 880, self.ground_y, "orange", 160)

        self.elevators = [
            Elevator(
                "L14_ELEVATOR", 1060, self.ground_y - 12,
                mid_y - 12, 90, color_name="purple", speed=9,
            ),
        ]

        # Split the middle floor around the lift shaft.
        self.platforms = [
            Platform(300, mid_y, 720, 14),
            Platform(1200, mid_y, 300, 14),
            Platform(300, top_y, 1200, 14),
            Platform(300, final_y, 1200, 14),
            Platform(1520, 870, 100, 14),  # mid -> top from right
            Platform(180, 660, 100, 14),   # top -> final from left
        ]

        self.buttons = [
            PressureButton("L14_PRE", 1120, top_y - 8, "cyan", ["L14_TOP_GATE"]),
            PressureButton("L14_POST", 700, top_y - 8, "cyan", ["L14_TOP_GATE"]),
        ]
        self.add_gate("L14_TOP_GATE", 900, top_y, "cyan", 145)

        self.flowers = [
            Flower(303, self.ground_y - 140, "water"),
            Flower(543, self.ground_y - 140, "fire"),
            Flower(765, self.ground_y - 138, "fire"),
            Flower(800, self.ground_y - 138, "water"),
            # Flowers on helper ledges between floors.
            Flower(1555, 825, "fire"),
            Flower(215, 615, "water"),
        ]

        self.add_exits(650, 1250, final_y)

    # ==================================================================
    # LEVEL 15 — SUPREME FINAL
    # ==================================================================

    def _build_15(self):
        self.name = "Supreme Final Temple"
        self.difficulty = "SUPREME"
        self._setup_reference_world(1950, 1400, 1335)

        low_y = 1125
        mid_y = 915
        top_y = 705
        final_y = 495

        self.fire_spawn = (90, self.ground_y - 42)
        self.water_spawn = (145, self.ground_y - 42)

        # Stage 1: stone logistics.
        self.crates = [StoneCrate(180, self.ground_y - 34)]
        self.buttons = [
            PressureButton(
                "L15_STONE", 360, self.ground_y - 8,
                "green", ["L15_GATE1"], allow_crate=True,
            ),
        ]
        self.add_gate("L15_GATE1", 520, self.ground_y, "green", 160)

        # Stage 2: elemental responsibilities, with safer spacing.
        self.hazards = [
            Hazard(650, self.ground_y - 12, 85, "lava"),
            Hazard(890, self.ground_y - 12, 85, "water"),
            Hazard(1140, self.ground_y - 12, 85, "acid"),
            Hazard(1360, mid_y - 12, 90, "water"),
            Hazard(1550, mid_y - 12, 90, "lava"),
        ]
        self.levers = [
            Lever("L15_FIRE", 785, self.ground_y - 10, "red", ["L15_GATE2"], owner="fire"),
            Lever("L15_WATER", 1030, self.ground_y - 10, "blue", ["L15_GATE2"], owner="water"),
        ]
        self.target_modes["L15_GATE2"] = "all"
        self.add_gate("L15_GATE2", 1265, self.ground_y, "orange", 160)

        # Stage 3: S-shaped vertical route, one ledge per ascent.
        self.platforms = [
            Platform(1190, low_y, 630, 14),
            Platform(1100, mid_y, 650, 14),
            Platform(1150, top_y, 670, 14),
            Platform(1050, final_y, 760, 14),
            Platform(1830, 1230, 100, 14),
            Platform(980, 1020, 110, 14),
            Platform(1830, 810, 100, 14),
            Platform(1000, 600, 110, 14),
        ]

        # Both characters must deliberately activate the final toggle together.
        self.levers.append(
            Lever(
                "L15_TEAM", 1420, top_y - 10,
                "yellow", ["L15_FINAL_GATE"], required_players=2,
            ),
        )
        self.add_gate("L15_FINAL_GATE", 1530, final_y, "yellow", 145)

        self.flowers = [
            Flower(693, self.ground_y - 140, "water"),
            Flower(933, self.ground_y - 140, "fire"),
            Flower(1150, self.ground_y - 138, "fire"),
            Flower(1185, self.ground_y - 138, "water"),
            Flower(1403, mid_y - 140, "fire"),
            Flower(1593, mid_y - 140, "water"),
            # Extra flowers on every helper ledge between floors.
            Flower(1865, 1185, "fire"),
            Flower(1026, 975, "water"),
            Flower(1865, 765, "fire"),
            Flower(1046, 555, "water"),
        ]

        self.add_exits(1620, 1740, final_y)


    # Compact variants of selected original layouts. No new physics.
    def _revised_2(self):
        self.name = "Basic Navigation"
        self._setup_reference_world(1200, 700, 620)
        self.fire_spawn = (80, 578)
        self.water_spawn = (140, 578)
        self.hazards = [Hazard(340, 608, 85, "water"), Hazard(680, 608, 85, "lava")]
        self.flowers = [Flower(370, 480, "fire"), Flower(710, 480, "water")]
        self.add_exits(1010, 1100, 620)

    def _revised_3(self):
        self.name = "Independent Routes"
        self._setup_reference_world(1200, 700, 620)
        self.fire_spawn = (1030, 578)
        self.water_spawn = (100, 578)
        self.hazards = [Hazard(330, 608, 80, "water"), Hazard(790, 608, 80, "lava"), Hazard(550, 608, 85, "acid")]
        self.platforms = [Platform(435, 520, 90, 14), Platform(675, 520, 90, 14), Platform(550, 420, 100, 14)]
        self.flowers = [Flower(365, 480, "water"), Flower(825, 480, "fire")]
        self.add_exits(605, 550, 420)

    def _revised_6(self):
        self.name = "Mirror Chambers"
        self._setup_reference_world(1200, 700, 620)
        self.fire_spawn = (80, 578)
        self.water_spawn = (1080, 578)
        # Each character controls the gate in the OTHER character's lane.
        self.levers = [Lever("L6_LEFT", 230, 610, "red", ["L6_RIGHT_GATE"], owner="fire"),
                       Lever("L6_RIGHT", 925, 610, "blue", ["L6_LEFT_GATE"], owner="water", on_direction=-1)]
        self.add_gate("L6_LEFT_GATE", 400, 620, "blue", 160)
        self.add_gate("L6_RIGHT_GATE", 770, 620, "red", 160)
        self.flowers = [Flower(300, 570, "fire"), Flower(880, 570, "water")]
        self.add_exits(510, 650, 620)

    def _revised_8(self):
        self.name = "Reservoir Split"
        self._setup_reference_world(1200, 700, 620)
        self.fire_spawn = (80, 578)
        self.water_spawn = (140, 578)
        self.hazards = [Hazard(260, 608, 85, "lava"), Hazard(490, 608, 85, "water")]
        self.levers = [Lever("L8_FIRE", 300, 610, "red", ["L8_GATE"], owner="fire"),
                       Lever("L8_WATER", 530, 610, "blue", ["L8_GATE"], owner="water")]
        self.target_modes["L8_GATE"] = "all"
        self.add_gate("L8_GATE", 820, 620, "cyan", 160)
        self.flowers = [Flower(295, 480, "water"), Flower(525, 480, "fire")]
        self.add_exits(1000, 1090, 620)

    def _revised_1(self):
        self.name = "Reference Temple I - Relay"
        self._setup_reference_world(1200, 700, 620)
        self.fire_spawn = (80, 578)
        self.water_spawn = (140, 578)
        self.buttons = [PressureButton("REF1_FRONT_PLATE", 420, 612, "yellow", ["REF1_GATE"]),
                        PressureButton("REF1_BACK_PLATE", 745, 612, "yellow", ["REF1_GATE"])]
        self.add_gate("REF1_GATE", 600, 620, "yellow", 160)
        self.flowers = [Flower(300, 570, "fire"), Flower(340, 570, "water")]
        self.add_exits(1000, 1090, 620)

    def _revised_15(self):
        self.name = "Team Synchronization"
        self._setup_reference_world(1500, 700, 620)
        self.fire_spawn = (80, 578)
        self.water_spawn = (140, 578)
        self.levers = [Lever("L15_FIRE", 300, 610, "red", ["L15_GATE2"], owner="fire"),
                       Lever("L15_WATER", 490, 610, "blue", ["L15_GATE2"], owner="water"),
                       Lever("L15_TEAM", 940, 610, "yellow", ["L15_FINAL_GATE"], required_players=2)]
        self.target_modes["L15_GATE2"] = "all"
        self.add_gate("L15_GATE2", 670, 620, "orange", 160)
        self.add_gate("L15_FINAL_GATE", 1170, 620, "yellow", 160)
        self.flowers = [Flower(200, 570, "fire"), Flower(230, 570, "water")]
        self.add_exits(1320, 1410, 620)
