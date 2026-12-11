"""Explicit finite-state safety checker. No executable predicates or model code."""
import argparse
import hashlib
import json
from collections import deque
from pathlib import Path


def check(model, max_states=10000):
    if type(max_states) is not int or max_states < 1:
        raise ValueError('max_states must be a positive integer')
    states, initial, edges, rules = (model[k] for k in ('states', 'initial', 'edges', 'invariants'))
    if not isinstance(states, dict) or not states or not isinstance(initial, list) or not initial:
        raise ValueError('nonempty state map and initial list required')
    if any(not isinstance(s, str) or not s or not isinstance(v, dict) for s, v in states.items()):
        raise ValueError('invalid state')
    if any(s not in states for s in initial) or len(set(initial)) != len(initial):
        raise ValueError('invalid initial state')
    if not isinstance(edges, list) or not isinstance(rules, list) or not rules:
        raise ValueError('edge list and nonempty invariant list required')
    graph = {s: [] for s in states}
    for edge in edges:
        a, b, action = (edge[k] for k in ('from', 'to', 'action'))
        if a not in states or b not in states or not isinstance(action, str) or not action:
            raise ValueError('invalid transition')
        graph[a].append((b, action))
    ids = set()
    predicates = []
    for rule in rules:
        ident, field, op, value = (rule[k] for k in ('id', 'field', 'op', 'value'))
        if not isinstance(ident, str) or not ident or ident in ids or not isinstance(field, str):
            raise ValueError('invalid or duplicate invariant ID/field')
        ids.add(ident)
        if op not in ('eq', 'ne', 'ge', 'le') or type(value) not in (bool, int, str):
            raise ValueError('unsupported predicate')
        if op in ('ge', 'le') and type(value) is not int:
            raise ValueError('ordered comparison requires integer')
        for s, fields in states.items():
            if field not in fields or type(fields[field]) is not type(value):
                raise ValueError('missing or mismatched field in state ' + s)
        predicates.append((ident, field, op, value))
    queue = deque(initial)
    parent = {s: None for s in initial}
    failures = {}
    visited = 0
    while queue and visited < max_states:
        s = queue.popleft()
        visited += 1
        for ident, field, op, value in predicates:
            actual = states[s][field]
            ok = {'eq': lambda: actual == value, 'ne': lambda: actual != value,
                  'ge': lambda: actual >= value, 'le': lambda: actual <= value}[op]()
            if not ok and ident not in failures:
                trace = []
                node = s
                while parent[node] is not None:
                    prev, action = parent[node]
                    trace.append({'from': prev, 'action': action, 'to': node})
                    node = prev
                failures[ident] = {'initial': node, 'steps': trace[::-1], 'state': s, 'actual': actual}
        for target, action in graph[s]:
            if target not in parent:
                parent[target] = (s, action)
                queue.append(target)
    complete = not queue
    results = [{'id': ident, 'status': 'falsified' if ident in failures else
                'finite-model-checked' if complete else 'unknown',
                'counterexample': failures.get(ident)} for ident, *_ in predicates]
    return {'model_sha256': hashlib.sha256(json.dumps(model, sort_keys=True, separators=(',', ':')).encode()).hexdigest(),
            'complete': complete, 'visited': visited, 'frontier': len(queue), 'declared_states': len(states),
            'results': results, 'scope': 'reachable states in supplied finite graph only; no implementation or liveness proof'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('model')
    p.add_argument('--max-states', type=int, default=10000)
    a = p.parse_args()
    result = check(json.loads(Path(a.model).read_text()), a.max_states)
    print(json.dumps(result, indent=2))
    return 1 if any(r['status'] == 'falsified' for r in result['results']) else 2 if not result['complete'] else 0


if __name__ == '__main__':
    raise SystemExit(main())
