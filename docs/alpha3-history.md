# Alpha.3: historical defect mining and property regression

Status: PARTIAL. Executable candidate scanner and ledger schema validator; one real documentation defect mapped to an executed property suite. No claim of exhaustive defect history.

## Usage
From the skill checkout:
```sh
python3 scripts/history.py scan --repo /path/to/authorized/repo --ref HEAD --limit 1000 > /tmp/history-report.json
python3 scripts/history.py validate --report /tmp/history-report.json --ledger docs/defect-ledger.json
python3 -m unittest discover -s scripts -p 'test_history.py' -v
node --test tests/immutability.test.mjs
```
Scan is read-only. It resolves a commit SHA and reports reachable commit subjects matching fix/bug/regression/hotfix keywords, without exporting subjects. It records depth limits and shallow status. Candidate commits are not confirmed defects; non-matching commits may contain fixes. Review diffs, PRs, issues, release notes and runtime evidence separately. Ledger entries must include a source SHA and disposition. Verified entries require a contract, test ID, replay command, evidence pointer, negative and positive controls; verified-property entries also require a property. Missing candidate mappings produce a nonzero exit. The validator checks metadata, not evidence authenticity, and never claims evidence verification. The initial ledger uses one entry per commit, not one per underlying defect; multi-defect commits need a richer schema before full coverage claims. Redact private data and use isolated worktrees for replay.

## Actual executed checks
Environment: Python 3.13.5, Git 2.47.3, Node v22.16.0. Direct GitHub access failed DNS resolution; connector reads and writes succeeded. Full checkout and host runs remain pending.
- Python test: 6/6 passed in 0.268 s. Seed 624; 24 commits, 25 scan limits, no subject leakage, clean worktree, missing mapping, duplicate SHA, null disposition reason, incomplete verified record and explicit schema-only status. Source blob d74e5922ea8bffcec072e99984747cb35643c9c0 and test blob 82f541a7718f5d97bd7c86862a59f08490f5c0f1 match tested local files.
- Node test blob 1402f07ab7d1018635c04b583c258effb48deffd. Exact snippets independently retrieved from base SKILL.md blob cf4cd7935929fbed0911f554f5c7fb3b8d4e1031 and corrected blob d1d2d35b9012896da835142d0533852e39008882. Reconstructed minimal local SKILL.md fixture, not full checkout. Corrected snippet: 3/3 tests pass, 121 exhaustive arrays over {-1,0,1} lengths 0..4 and 1024 seeded arrays length 0..128 over finite safe integers including extremes (seed 624). Original snippet: exit 1; negative control passes, finite and seeded property tests fail. Failures include exact replay input for seeded cases. No general proof or automatic shrinking claimed.
- Remote compare confirms fix commit 2a6ff925efae9ffc5dd53e23a71c06572a96a986 changed SKILL.md relative to c1eb4ab. The default-branch commit search for fix returned no hits; it is not evidence that the development branch has no defects. CS-001 is recorded based on the actual fetched snippets and focused replay.

## Next gates
Scan a complete authorized checkout; inspect actual PR/issue/diff evidence, allow multiple defects per commit, implement property shrinking where justified, and run host/project regression suites. No PARENO or other repository edits. No merge or release.
