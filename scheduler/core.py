"""Discrete-day, nonpreemptive, finish-to-start scheduling.
Days are zero-based; intervals are half-open. Calendar availability is required
on every occupied day. Resource pools have integer renewable capacity.
"""
from dataclasses import dataclass
from collections import defaultdict
import heapq

@dataclass(frozen=True)
class Task:
    id: str
    project: str
    duration: int
    predecessors: tuple[str, ...]
    demands: dict[str, int]
    calendar: str

@dataclass(frozen=True)
class Problem:
    tasks: tuple[Task, ...]
    capacities: dict[str, int]
    calendars: dict[str, frozenset[int]]
    horizon: int


def parse(raw):
    def integer(x, minimum=0):
        if type(x) is not int or x < minimum:
            raise ValueError(f'Expected integer >= {minimum}: {x!r}')
        return x
    horizon = integer(raw['horizon'], 1)
    capacities = {k: integer(v, 1) for k,v in raw['capacities'].items()}
    calendars = {k: frozenset(integer(d) for d in days) for k,days in raw['calendars'].items()}
    if any(d >= horizon for days in calendars.values() for d in days):
        raise ValueError('Calendar day outside horizon')
    tasks = tuple(Task(t['id'], t['project'], integer(t['duration'], 1), tuple(t['predecessors']),
                       {k:integer(v,1) for k,v in t['demands'].items()}, t['calendar']) for t in raw['tasks'])
    p = Problem(tasks, capacities, calendars, horizon)
    topological(p)
    for t in tasks:
        if t.calendar not in calendars: raise ValueError(f'Unknown calendar: {t.calendar}')
        for r,v in t.demands.items():
            if r not in capacities or v > capacities[r]: raise ValueError(f'Invalid demand: {t.id}/{r}')
    return p


def topological(p):
    by_id = {t.id:t for t in p.tasks}
    if len(by_id) != len(p.tasks): raise ValueError('Duplicate task ID')
    children = defaultdict(list)
    indegree = {}
    for t in p.tasks:
        if len(set(t.predecessors)) != len(t.predecessors): raise ValueError('Duplicate predecessor')
        indegree[t.id] = len(t.predecessors)
        for pred in t.predecessors:
            if pred not in by_id: raise ValueError(f'Unknown predecessor: {pred}')
            children[pred].append(t.id)
    ready = [k for k,v in indegree.items() if v == 0]; heapq.heapify(ready)
    order = []
    while ready:
        k = heapq.heappop(ready); order.append(k)
        for child in children[k]:
            indegree[child] -= 1
            if indegree[child] == 0: heapq.heappush(ready, child)
    if len(order) != len(by_id): raise ValueError('Dependency cycle')
    return order


def critical_path(p):
    """Dependency-only CPM; ignores resources and calendars (lower bound)."""
    order = topological(p); by_id = {t.id:t for t in p.tasks}
    es, ef, ls, lf = {}, {}, {}, {}
    children = defaultdict(list)
    for k in order:
        t = by_id[k]
        es[k] = max((ef[j] for j in t.predecessors), default=0)
        ef[k] = es[k] + t.duration
        for j in t.predecessors: children[j].append(k)
    bound = max(ef.values(), default=0)
    for k in reversed(order):
        lf[k] = min((ls[j] for j in children[k]), default=bound)
        ls[k] = lf[k] - by_id[k].duration
    return {'lower_bound':bound, 'tasks':{k:{'earliest_start':es[k], 'earliest_finish':ef[k], 'latest_start':ls[k], 'latest_finish':lf[k], 'slack':ls[k]-es[k]} for k in order}}


def schedule(p):
    """Baseline serial generation in deterministic topological order.
    Failure to find a slot is NOT proof of global infeasibility.
    """
    by_id = {t.id:t for t in p.tasks}; usage = defaultdict(int); starts = {}
    for k in topological(p):
        t = by_id[k]
        earliest = max((starts[j]+by_id[j].duration for j in t.predecessors), default=0)
        for s in range(earliest, p.horizon-t.duration+1):
            days = range(s,s+t.duration)
            if all(d in p.calendars[t.calendar] for d in days) and all(usage[r,d]+v <= p.capacities[r] for r,v in t.demands.items() for d in days):
                starts[k] = s
                for r,v in t.demands.items():
                    for d in days: usage[r,d] += v
                break
        else: raise ValueError(f'Baseline could not place {k} within horizon; feasibility unknown')
    return starts


def validate(p, starts):
    """Recompute constraints independently from the scheduler's usage state."""
    errors = []; by_id = {t.id:t for t in p.tasks}; usage = defaultdict(int)
    for k in sorted(set(starts)-set(by_id)): errors.append(f'Unknown scheduled task {k}')
    for t in p.tasks:
        s = starts.get(t.id)
        if type(s) is not int or s < 0 or s+t.duration > p.horizon:
            errors.append(f'Invalid/missing start for {t.id}'); continue
        for j in t.predecessors:
            if type(starts.get(j)) is not int or starts[j]+by_id[j].duration > s: errors.append(f'Dependency violation {j} -> {t.id}')
        for d in range(s,s+t.duration):
            if d not in p.calendars[t.calendar]: errors.append(f'Calendar violation {t.id} day {d}')
            for r,v in t.demands.items(): usage[r,d] += v
    for (r,d),v in sorted(usage.items()):
        if v > p.capacities[r]: errors.append(f'Capacity violation {r} day {d}: {v}')
    return errors


def solve(p):
    starts = schedule(p); errors = validate(p,starts)
    if errors: raise RuntimeError('; '.join(errors))
    return {'makespan':max((starts[t.id]+t.duration for t in p.tasks), default=0), 'dependency_lower_bound':critical_path(p)['lower_bound'], 'violations':errors, 'tasks':[{'id':t.id,'project':t.project,'start':starts[t.id],'finish':starts[t.id]+t.duration,'calendar':t.calendar,'demands':t.demands} for t in p.tasks]}
