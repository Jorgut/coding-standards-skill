# Alpha.2: executable measurement tools

Status: PARTIAL. Implemented and locally tested a dependency-free Python 3.10+ measurement helper. Pilot project, host runtime and full checkout tests are pending.

## Run

From the skill checkout:

```sh
python3 -m unittest discover -s scripts -p 'test_measure.py' -v
python3 scripts/measure.py bench --base '["python3","baseline.py"]' --candidate '["python3","candidate.py"]' --runs 7 --warmup 2
python3 scripts/measure.py loc --repo /path/to/project --base BASE_SHA --candidate CANDIDATE_SHA --ext .ts --ext .tsx --root src --exclude src/tests
```

Replace paths/commands and commit placeholders with authorized real values. Benchmark launches explicitly supplied commands (without a shell), not a sandbox; only execute trusted workloads in isolated worktrees with no production credentials or destructive side effects. Output includes commands and absolute paths, so redact before sharing; never pass secrets as command arguments. Require meaningful deterministic stdout; identical stdout alone does not establish behavioral equivalence. Capture separate contract tests, stderr, resource metrics, hardware/runtime and workload metadata as required. Process startup is included; do not use for microbenchmarks. Use explicit source extensions and repository-relative root/exclude prefixes without trailing slash; tests, generated and vendor files must be scoped out explicitly. LOC is physical lines including comments/blanks; no deletion or reachability assessment is performed. The Git comparison is read-only and compares immutable commit snapshots, not working-tree changes.

## Executed evidence (local isolated fixture)

Python 3.13.5, Git 2.47.3. Four unittest checks passed: matching output, mismatching output rejected, nonzero exit rejected, scoped commit inventory (4 to 2 fixture lines, excluded test file, clean working tree). Local source/test blob hashes match remote: fcd551bef28e2f94195bd6d707d5741db6859c5b and 42ad0ece39a1ee61766dc639964e2c6442352b25.

Synthetic demonstration only: membership count for 12000 integers, list versus set, one warmup and five measured repetitions, alternating order. Both produced identical stdout SHA256 cc9f23a77ecea60b29786c934ac6c3f8fbe766405b3dc3f2b4b02679be56ba88.
Baseline samples (ms): 1130.84812, 1132.811073, 1134.806892, 1194.532079, 1051.593351.
Candidate samples (ms): 678.784775, 704.196006, 722.47972, 747.363236, 607.868707.
Medians 1132.811073 / 704.196006 ms = 1.6086587588512964x. Host load and startup included; not a production speedup. Fixture LOC reduction is not production reduction.

## Remaining
Direct clone failed DNS for github.com; no complete checkout or agent-host validation. PARENO code search for normalize returned no matches; no PARENO files changed and no product performance claimed. Continue with authorized real workload and contract tests, then verify dead-code candidates with build and runtime coverage. No merge/release or additional dependencies.
