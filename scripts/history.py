#!/usr/bin/env python3
"""Read-only Git defect candidate scan and evidence ledger validation."""
import argparse
import json
import re
import subprocess
from pathlib import Path

FIX = re.compile(r'\b(?:fix(?:es|ed)?|bug(?:fix)?|regression|hotfix)\b', re.I)
SHA = re.compile(r'(?:[0-9a-f]{40}|[0-9a-f]{64})\Z')
STATES = {'pending', 'duplicate', 'not-defect', 'out-of-scope', 'unreproducible',
          'inaccessible', 'verified-regression', 'verified-property'}


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args])


def scan(repo, ref, limit):
    if not 1 <= limit <= 100000:
        raise ValueError('limit must be 1..100000')
    head = git(repo, 'rev-parse', '--verify', '--end-of-options', ref + '^{commit}').decode().strip()
    shallow = git(repo, 'rev-parse', '--is-shallow-repository').decode().strip() == 'true'
    records = git(repo, 'log', '--format=%H%x00%s', '--max-count=' + str(limit + 1), head).decode('utf-8', 'replace').rstrip('\n').split('\n')
    candidates = []
    for row in records[:limit]:
        sha, subject = row.split('\0', 1)
        if FIX.search(subject):
            candidates.append({'source_sha': sha, 'reason': 'subject-keyword', 'status': 'pending'})
    return {'head': head, 'shallow': shallow, 'scanned': min(len(records), limit),
            'truncated': len(records) > limit, 'candidates': candidates,
            'scope': 'reachable commit subjects only; no issue/PR/diff inspection; false positives and negatives possible'}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def validate(report, ledger):
    if not isinstance(ledger, list):
        raise ValueError('ledger must be an array')
    required = {c['source_sha'] for c in report['candidates']}
    seen = set()
    counts = dict.fromkeys(sorted(STATES), 0)
    for row in ledger:
        sha, state = row.get('source_sha'), row.get('status')
        if not isinstance(sha, str) or not SHA.fullmatch(sha) or sha in seen or state not in STATES:
            raise ValueError('invalid or duplicate source SHA/status')
        seen.add(sha)
        counts[state] += 1
        if state.startswith('verified-'):
            for key in ('contract', 'test_id', 'replay_command', 'evidence', 'negative_control', 'positive_control'):
                if not isinstance(row.get(key), str) or not row[key].strip():
                    raise ValueError('missing evidence field: ' + key)
            if state == 'verified-property' and not nonempty(row.get('property')):
                raise ValueError('missing property')
        elif state != 'pending' and not nonempty(row.get('reason')):
            raise ValueError('missing disposition reason')
    return {'candidate_count': len(required), 'mapped_candidates': len(required & seen),
            'missing_candidates': sorted(required - seen), 'additional_records': sorted(seen - required),
            'dispositions': counts, 'evidence_verified': False,
            'scope': 'schema validation only; evidence contents and execution require independent review'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='mode', required=True)
    s = sub.add_parser('scan')
    s.add_argument('--repo', default='.')
    s.add_argument('--ref', default='HEAD')
    s.add_argument('--limit', type=int, default=1000)
    v = sub.add_parser('validate')
    v.add_argument('--report', required=True)
    v.add_argument('--ledger', required=True)
    a = p.parse_args()
    result = scan(a.repo, a.ref, a.limit) if a.mode == 'scan' else validate(
        json.loads(Path(a.report).read_text()), json.loads(Path(a.ledger).read_text()))
    print(json.dumps(result, indent=2))
    return 1 if result.get('missing_candidates') else 0


if __name__ == '__main__':
    raise SystemExit(main())
