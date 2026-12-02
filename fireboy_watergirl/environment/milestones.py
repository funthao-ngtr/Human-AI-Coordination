"""Conservative V3 outcome detectors for Task 1 A1/S1/S2/O3.

No reward is generated just for touching a control or changing its state.
Unverified/unsupported outcomes deliberately receive no milestone credit.
"""
from game.rewards.rewards import Milestone


def _side(rect, obstacle):
    if rect.right <= obstacle.left:
        return -1
    if rect.left >= obstacle.right:
        return 1
    return 0


def _vertical(rect, obstacle):
    return rect.top >= obstacle.top and rect.bottom <= obstacle.bottom


class MilestoneTracker:
    def __init__(self, level):
        self.level = level
        self.spec = {}
        self.door_apertures = {d.target_id: d.rect.copy() for d in level.doors}
        self.lever_authors = {l.control_id: set() for l in level.levers}
        self.door_pending = {}
        self.hazard_pending = {}
        self.lift_pending = {}
        self.events = []
        for i,h in enumerate(level.hazards):
            if h.type != 'acid': self.spec[f'hazard:{i}'] = 'subgoal'
        for d in level.doors:
            has_button = any(d.target_id in b.target_ids for b in level.buttons)
            self.spec[f'door:{d.target_id}'] = 'cooperation' if has_button else 'interaction'
        for lift in level.elevators:
            self.spec[f'lift:{lift.target_id}'] = 'cooperation'

    def _controls(self, target, players):
        """Return control author sets; empty = inactive/unattributed."""
        controls=[]
        for b in self.level.buttons:
            if target not in b.target_ids: continue
            zone=b.rect.inflate(0,8);zone.y-=4
            authors={a for a,p in players.items() if b._eligible(p) and zone.colliderect(p.rect)}
            controls.append((authors if b.active and len(authors)>=b.required_players else set(),b.required_players))
        for l in self.level.levers:
            if target not in l.target_ids: continue
            controls.append((set(self.lever_authors[l.control_id]) if l.active else set(),l.required_players))
        return controls

    def _support(self,target,players,beneficiary,controls=None):
        """Partner must be necessary to the currently attributed activation."""
        controls=self._controls(target,players) if controls is None else controls
        other='water' if beneficiary=='fire' else 'fire'
        if not controls: return False
        combine=all if self.level.target_modes.get(target)=='all' else any
        active=combine(len(authors)>=required for authors,required in controls)
        without=combine(len(authors-{other})>=required for authors,required in controls)
        return active and not without

    def begin(self,players):
        self.events=[]
        self.before={a:p.rect.copy() for a,p in players.items()}
        self.grounded={a:p.on_ground for a,p in players.items()}
        self.prior_controls={d.target_id:self._controls(d.target_id,players) for d in self.level.doors}

    def after_movement(self,players):
        for a,p in players.items():
            old=self.before[a];new=p.rect
            for d in self.level.doors:
                key=(d.target_id,a);eid=f'door:{d.target_id}';kind=self.spec[eid]
                full=self.door_apertures[d.target_id]
                prev_side,next_side=_side(old,full),_side(new,full)
                controls=self.prior_controls[d.target_id]
                authors=set().union(*(s for s,_ in controls)) if controls else set()
                combine=all if self.level.target_modes.get(d.target_id)=='all' else any
                active=bool(controls) and combine(len(s)>=n for s,n in controls)
                supported=self._support(d.target_id,players,a,controls) if kind=='cooperation' else active and bool(authors)
                valid=supported and _vertical(new,full) and _vertical(old,full) and d.rect.height<d.full_height and not new.colliderect(d.rect)
                if not valid:
                    self.door_pending.pop(key,None);continue
                if prev_side and not next_side:
                    self.door_pending[key]=(prev_side,authors)
                elif key in self.door_pending:
                    entry, prior_authors=self.door_pending[key]
                    common=prior_authors & authors
                    if not common:
                        self.door_pending.pop(key,None);continue
                    if next_side:
                        self.door_pending.pop(key,None)
                        if next_side==-entry:
                            actors=('fire','water') if kind=='cooperation' else tuple(sorted(common))
                            self.events.append(Milestone(kind,eid,actors))
                    else: self.door_pending[key]=(entry,common)
            # A1: walk across an element-compatible pool on its supporting floor.
            for i,h in enumerate(self.level.hazards):
                if (a,h.type) not in (('fire','lava'),('water','water')):continue
                key=(i,a);r=h.rect;ps,ns=_side(old,r),_side(new,r)
                if not (self.grounded[a] and p.on_ground and old.bottom==r.bottom==new.bottom):
                    self.hazard_pending.pop(key,None);continue
                if ps and not ns: self.hazard_pending[key]=ps
                elif key in self.hazard_pending and ns:
                    entry=self.hazard_pending.pop(key)
                    if ns==-entry:self.events.append(Milestone('subgoal',f'hazard:{i}',(a,)))

    def after_lever(self,lever,players,movement,was_active):
        if not lever.active:
            self.lever_authors[lever.control_id].clear();return
        if was_active: return  # preserve the actor(s) who actually changed OFF -> ON
        zone=lever.base_rect.inflate(30,34)
        eligible=[(a,p) for a,p in players.items() if lever._eligible(p) and zone.colliderect(p.rect)]
        directions=[(a,1 if movement[p]>0 else -1) for a,p in eligible if movement[p]]
        # Match the game engine's ordered choice of eligible moving actors.
        if lever.required_players==1 and directions and directions[0][1]==lever.on_direction:
            self.lever_authors[lever.control_id]={directions[0][0]}
        elif lever.required_players==2 and len(directions)==2 and all(d==lever.on_direction for _,d in directions):
            self.lever_authors[lever.control_id]={a for a,_ in directions}

    def after_lift(self,lift,previous,dy,riders,players):
        for a in players:
            key=(lift.target_id,a)
            if not (a in riders and dy and (lift.end_y-previous.y)*dy>0 and self._support(lift.target_id,players,a)):
                self.lift_pending.pop(key,None);continue
            if previous.y==lift.start_y:self.lift_pending[key]=True
            if self.lift_pending.get(key) and lift.rect.y==lift.end_y:
                self.events.append(Milestone('cooperation',f'lift:{lift.target_id}',('fire','water')))
                self.lift_pending.pop(key,None)

    def history(self):
        return {'lever_authors':{k:sorted(v) for k,v in self.lever_authors.items()},
                'door_pending':[{ 'target':k[0],'agent':k[1],'side':v[0],'authors':sorted(v[1])} for k,v in sorted(self.door_pending.items())],
                'hazard_pending':[{ 'index':k[0],'agent':k[1],'side':v} for k,v in sorted(self.hazard_pending.items())],
                'lift_pending':[{ 'target':k[0],'agent':k[1]} for k in sorted(self.lift_pending)]}
