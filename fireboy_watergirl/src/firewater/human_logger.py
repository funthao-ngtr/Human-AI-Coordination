"""Sparse, event-triggered demonstration logger. No per-frame data or images."""
import csv
import json
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path


def action(left, right, jump):
    return {'left': bool(left), 'right': bool(right), 'jump': bool(jump)}


def _rect(obj):
    r = obj.rect
    return [r.x, r.y, r.width, r.height]


def _id(obj, idx, attrs=('control_id', 'target_id')):
    for attr in attrs:
        v = getattr(obj, attr, None)
        if v is not None:
            return str(v)
    return f'{type(obj).__name__}_{idx}'


def _safe_id(value):
    return re.sub(r'[^A-Za-z0-9_-]', '_', value or 'unknown')[:32]


class HumanSessionLogger:
    def __init__(self, root, fire_id, water_id, pair_id=None, round_id=1):
        # Writable independent of the install directory (including PyInstaller).
        if sys.platform == 'win32':
            import os
            data_root = Path(os.environ.get('LOCALAPPDATA', str(Path.home()))) / 'FireWaterResearch' / 'sessions'
        else:
            data_root = Path.home() / 'FireWaterResearch' / 'sessions'
        self.dir = data_root / f'{datetime.now():%Y%m%d_%H%M%S}_{_safe_id(fire_id)}_{_safe_id(water_id)}'
        self.dir.mkdir(parents=True, exist_ok=True)
        self.frame_dir = self.dir / 'event_frames'
        self.frame_dir.mkdir()
        self.data_fp = (self.dir / 'trajectory.jsonl').open('w', encoding='utf-8', buffering=1)
        self.event_fp = (self.dir / 'events.csv').open('w', newline='', encoding='utf-8')
        self.events_writer = csv.writer(self.event_fp)
        self.events_writer.writerow(['time_ms', 'level', 'type', 'target', 'details'])
        self.events_fp_flush = self.event_fp.flush
        self.fire_id, self.water_id = fire_id, water_id
        self.pair_id, self.round_id = pair_id, round_id
        self.start_ms = None
        self.previous = None
        self.pending = None
        self.frame_index = 0
        self.frames = []
        self.count = 0
        self.closed = False
        self.meta = {'schema_version': 1, 'fire_id': fire_id, 'water_id': water_id,
                     'pair_id': pair_id, 'round_id': round_id, 'started_at': datetime.now().isoformat(),
                     'sampling': 'action_or_interaction_changes_only',
                     'video_type': 'sparse event storyboard, not continuous footage',
                     'session_dir': str(self.dir)}
        (self.dir / 'metadata.json').write_text(json.dumps(self.meta, indent=2), encoding='utf-8')

    def record(self, level, fire, water, buttons, levers, doors, elevators, flowers,
               old_fire_pos, old_water_pos, fire_action, water_action, fire_dx, water_dx,
               now, lives, deaths, fire_danger, water_danger, success):
        """Record ONLY meaningful transitions; game calls this once per simulation tick."""
        if self.closed:
            return
        if self.start_ms is None:
            self.start_ms = now
        t = int(now - self.start_ms)
        controls = {
            'buttons': { _id(v,i): bool(v.active) for i,v in enumerate(buttons)},
            'levers': { _id(v,i): bool(v.active) for i,v in enumerate(levers)},
            # Door position changes continuously while animating; compare open/closed phase instead.
            'doors': { _id(v,i): ('open' if v.rect.height == 0 else 'closed' if v.rect.height >= getattr(v,'full_height',0) else 'moving') for i,v in enumerate(doors)},
            'elevators': {_id(v,i): ('top' if v.rect.y == v.end_y else 'bottom' if v.rect.y == v.start_y else 'moving') for i,v in enumerate(elevators)},
            'flowers': {str(i): bool(v.collected) for i,v in enumerate(flowers)}
        }
        players = {
            'fire': {'id': self.fire_id, 'rect': _rect(fire), 'vy': float(fire.vy), 'on_ground': bool(fire.on_ground), 'action': fire_action},
            'water': {'id': self.water_id, 'rect': _rect(water), 'vy': float(water.vy), 'on_ground': bool(water.on_ground), 'action': water_action},
        }
        signature = {
            'level': level.number,
            'actions': [fire_action, water_action],
            'grounded': [bool(fire.on_ground), bool(water.on_ground)],
            'controls': controls,
            'lives': lives, 'deaths': deaths,
            'danger': [fire_danger, water_danger], 'success': bool(success)
        }
        changes = []
        if self.previous is None:
            changes.append(('session', 'start', 'initial state'))
        else:
            old = self.previous
            if old['level'] != signature['level']:
                changes.append(('level', str(level.number), 'level transition'))
            for name, i in [('fire',0), ('water',1)]:
                if old['actions'][i] != signature['actions'][i]:
                    changes.append(('action', name, json.dumps(signature['actions'][i])))
                if old['grounded'][i] != signature['grounded'][i]:
                    changes.append(('movement', name, 'landed' if signature['grounded'][i] else 'airborne'))
            for group in controls:
                for key, state in controls[group].items():
                    if old['controls'].get(group, {}).get(key) != state:
                        changes.append((group, key, str(state)))
            for key in ['lives', 'deaths', 'success']:
                if old[key] != signature[key]:
                    changes.append((key, '', str(signature[key])))
            if old['danger'] != signature['danger']:
                changes.append(('danger', '', str(signature['danger'])))
        self.previous = signature
        if not changes:
            return
        snapshot = {
            'event_index': self.count, 'time_ms': t, 'level_id': level.number,
            'players': players, 'controls': controls,
            'crates': [_rect(x) for x in level.crates],
            'hazards': [{'type': x.type, 'rect': _rect(x)} for x in level.hazards],
            'exits': [{'element': x.element, 'rect': _rect(x)} for x in level.exits],
            'lives': lives, 'deaths': deaths, 'success': bool(success),
            'events': [{'type': typ, 'target': target, 'detail': detail} for typ,target,detail in changes]
        }
        self.data_fp.write(json.dumps(snapshot, ensure_ascii=False, separators=(',', ':')) + '\n')
        for typ, target, detail in changes:
            self.events_writer.writerow([t, level.number, typ, target, detail])
        self.events_fp_flush()
        self.pending = {'time_ms': t, 'event_index': self.count}
        self.count += 1

    def capture(self, screen):
        """Called after rendering. Saves ONE PNG for the latest recorded event only."""
        if self.pending is None or self.closed:
            return
        import pygame
        rec = self.pending
        self.pending = None
        name = f'frame_{self.frame_index:06d}.png'
        pygame.image.save(screen, str(self.frame_dir / name))
        self.frames.append((name, rec['time_ms']))
        self.frame_index += 1

    def close(self):
        if self.closed:
            return
        self.closed = True
        self.data_fp.close()
        self.event_fp.close()
        self.meta['ended_at'] = datetime.now().isoformat()
        self.meta['event_count'] = self.count
        self.meta['image_count'] = len(self.frames)
        (self.dir / 'metadata.json').write_text(json.dumps(self.meta, indent=2), encoding='utf-8')
        self._make_video()

    def _make_video(self):
        if not self.frames:
            return
        # Use bundled ffmpeg binary. Duration is between recorded events;
        # static pictures between events are an explicit limitation.
        try:
            import imageio_ffmpeg
            ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
            concat_path = self.dir / 'event_frames.txt'
            with concat_path.open('w', encoding='utf-8') as fp:
                for i, (name, when) in enumerate(self.frames):
                    fp.write(f"file 'event_frames/{name}'\n")
                    next_when = self.frames[i + 1][1] if i + 1 < len(self.frames) else when + 500
                    duration = max(0.04, (next_when - when) / 1000)
                    fp.write(f'duration {duration:.4f}\n')
                fp.write(f"file 'event_frames/{self.frames[-1][0]}'\n")
            args = [ffmpeg, '-hide_banner', '-loglevel', 'error', '-y', '-safe', '0', '-f', 'concat',
                    '-i', str(concat_path), '-vf', 'fps=10,scale=960:-2', '-pix_fmt', 'yuv420p',
                    str(self.dir / 'gameplay_events.mp4')]
            subprocess.run(args, cwd=self.dir, check=True, timeout=300, capture_output=True)
            self.meta['video_status'] = 'created'
        except Exception as exc:
            self.meta['video_status'] = f'failed: {exc}'
            (self.dir / 'video_error.txt').write_text(str(exc), encoding='utf-8')
        (self.dir / 'metadata.json').write_text(json.dumps(self.meta, indent=2), encoding='utf-8')
