"""Full observable game-world snapshot (not a partial policy observation)."""

def rect(r):
    return [int(r.x), int(r.y), int(r.w), int(r.h)]


def true_state(level, players, step, done=False, success=False, deaths=0):
    def obj_id(obj, fallback):
        return getattr(obj, "control_id", getattr(obj, "target_id", fallback))
    return {
        "schema_version": 2,
        "level_id": level.number,
        "world": {"width": level.width, "height": level.height, "ground_y": level.ground_y},
        "step": step,
        "done": done,
        "success": success,
        "death": deaths,
        "players": {key: {"rect": rect(p.rect), "vx": getattr(p, "current_dx", 0), "vy": float(p.vy), "pos_x": float(p.pos_x), "pos_y": float(p.pos_y), "input_locked": p.input_locked, "on_ground": p.on_ground, "jump_held": p.jump_held, "at_goal": getattr(p, "at_goal", False)} for key,p in players.items()},
        "platforms": [rect(o.rect) for o in level.platforms],
        "hazards": [{"rect": rect(o.rect), "type": o.type} for o in level.hazards],
        "buttons": [{"id": obj_id(o, str(i)), "rect": rect(o.rect), "active": bool(o.active), "owner": o.owner, "targets": list(o.target_ids), "required_players": o.required_players, "allow_crate": o.allow_crate} for i,o in enumerate(level.buttons)],
        "levers": [{"id": obj_id(o, str(i)), "rect": rect(o.base_rect), "active": bool(o.active), "owner": o.owner, "targets": list(o.target_ids), "required_players": o.required_players, "on_direction": o.on_direction, "direction": o.direction} for i,o in enumerate(level.levers)],
        "doors": [{"id": obj_id(o, str(i)), "rect": rect(o.rect), "closed_rect": [o.x, o.closed_y, o.width, o.full_height], "panel_y": o.panel_y, "speed": o.speed, "open_fraction": 1.0 - o.rect.height/max(1,o.full_height)} for i,o in enumerate(level.doors)],
        "elevators": [{"id": obj_id(o, str(i)), "rect": rect(o.rect), "start_y": o.start_y, "end_y": o.end_y, "speed": o.speed} for i,o in enumerate(level.elevators)],
        "crates": [{"rect": rect(o.rect)} for o in level.crates],
        "flowers": [{"rect": rect(o.rect), "owner": o.owner, "collected": o.collected} for o in level.flowers],
        "goals": [{"rect": rect(o.rect), "owner": o.element} for o in level.exits],
        "target_modes": dict(level.target_modes),
    }
