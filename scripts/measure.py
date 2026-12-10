#!/usr/bin/env python3
"""Git inventory is read-only; benchmark executes authorized commands. Python 3.10+."""
import argparse
import hashlib
import json
import statistics
import subprocess
import time
from pathlib import Path


def command(value):
    args = json.loads(value)
    if not isinstance(args, list) or not args or not all(isinstance(x, str) and x for x in args):
        raise ValueError('command must be a nonempty JSON string array')
    return args


def benchmark(base, candidate, base_dir, candidate_dir, runs=7, warmup=2, timeout=60):
    if runs < 3 or warmup < 0 or timeout <= 0:
        raise ValueError('require runs >= 3, warmup >= 0 and timeout > 0')
    samples = {'baseline': [], 'candidate': []}
    configs = {'baseline': (base, base_dir), 'candidate': (candidate, candidate_dir)}
    expected = None
    for i in range(warmup + runs):
        order = list(configs) if i % 2 == 0 else list(reversed(configs))
        for key in order:
            args, cwd = configs[key]
            start = time.perf_counter_ns()
            result = subprocess.run(args, cwd=cwd, capture_output=True, timeout=timeout, check=True)
            elapsed = (time.perf_counter_ns() - start) / 1e6
            digest = hashlib.sha256(result.stdout).hexdigest()
            if expected is None:
                expected = digest
            if digest != expected:
                raise ValueError(f'stdout mismatch at {key}, iteration {i}')
            if i >= warmup:
                samples[key].append(elapsed)
    medians = {key: statistics.median(values) for key, values in samples.items()}
    return {'metric': 'process wall time including startup (ms)', 'runs': runs, 'warmup': warmup,
            'commands': {key: args for key, (args, _) in configs.items()},
            'directories': {key: str(Path(cwd).resolve()) for key, (_, cwd) in configs.items()},
            'stdout_sha256': expected, 'samples_ms': samples, 'median_ms': medians,
            'speedup': medians['baseline'] / medians['candidate'] if medians['candidate'] else None,
            'limitations': 'stdout equivalence only; side effects and resource costs not checked'}


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args])


def inventory(repo, ref, extensions, roots, excludes):
    sha = git(repo, 'rev-parse', '--verify', '--end-of-options', ref + '^{commit}').decode().strip()
    rows = git(repo, 'ls-tree', '-rz', sha).split(b'\0')
    counts = {'included': 0, 'excluded': 0, 'non_source': 0, 'special': 0}
    lines = 0
    def inside(path, prefixes):
        return any(path == p or path.startswith(p + '/') for p in prefixes)
    for row in filter(None, rows):
        meta, raw = row.split(b'\t', 1)
        mode, kind, obj = meta.decode().split()
        path = raw.decode('utf-8', errors='surrogateescape')
        if kind != 'blob' or mode not in ('100644', '100755'):
            counts['special'] += 1
        elif (roots and not inside(path, roots)) or inside(path, excludes):
            counts['excluded'] += 1
        elif Path(path).suffix not in extensions:
            counts['non_source'] += 1
        else:
            data = git(repo, 'cat-file', 'blob', obj)
            if b'\0' in data:
                raise ValueError(f'binary blob classified as source: {path}')
            lines += len(data.splitlines())
            counts['included'] += 1
    return {'commit': sha, 'physical_lines': lines, 'file_counts': counts}


def reduction(repo, base, candidate, extensions, roots, excludes):
    if not extensions or any(not x.startswith('.') for x in extensions):
        raise ValueError('explicit source extensions required')
    b = inventory(repo, base, extensions, roots, excludes)
    c = inventory(repo, candidate, extensions, roots, excludes)
    before, after = b['physical_lines'], c['physical_lines']
    return {'baseline': b, 'candidate': c, 'extensions': extensions, 'roots': roots,
            'excludes': excludes, 'line_delta': after - before,
            'reduction_percent': (before - after) * 100 / before if before else None,
            'limitations': 'physical lines include comments and blanks; not proof of safe deletion'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='mode', required=True)
    b = sub.add_parser('bench')
    b.add_argument('--base', required=True, type=command)
    b.add_argument('--candidate', required=True, type=command)
    b.add_argument('--base-dir', default='.')
    b.add_argument('--candidate-dir', default='.')
    b.add_argument('--runs', type=int, default=7)
    b.add_argument('--warmup', type=int, default=2)
    b.add_argument('--timeout', type=float, default=60)
    r = sub.add_parser('loc')
    r.add_argument('--repo', default='.')
    r.add_argument('--base', required=True)
    r.add_argument('--candidate', required=True)
    r.add_argument('--ext', action='append', required=True)
    r.add_argument('--root', action='append', default=[])
    r.add_argument('--exclude', action='append', default=[])
    a = p.parse_args()
    if a.mode == 'bench':
        result = benchmark(a.base, a.candidate, a.base_dir, a.candidate_dir, a.runs, a.warmup, a.timeout)
    else:
        result = reduction(a.repo, a.base, a.candidate, a.ext, a.root, a.exclude)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
