# V2.0-beta candidate acceptance

Overall: PARTIAL. Complete GitHub-hosted checkout regression verified. First real repository module pilot executed. Agent host loading, independent review, and production workload verification remain open. No release or merge authorization.

## Complete checkout and CI
Alpha.5 head f320166c57c11ea5acf3f8be8718b3f69e273186: GitHub recursive Git tree API returned 26 tracked blobs, truncated=false (including LICENSE and .gitignore). Local DNS still prevents a direct git clone; codex, claude and opencode executables were not found on PATH. The earlier local fixture runs were not full checkout runs.

Added .github/workflows/engineering-assurance.yml with contents: read, persist-credentials: false, full history checkout, 10-minute job timeout, Python and Node suites, expected CLI exit checks, and tracked checkout unchanged check. No deployment, publishing, or secrets required.

Verified GitHub Actions results:
- Push run [48737160018](https://github.com/Jorgut/coding-standards-skill/actions/runs/48737160018), commit 64e677699d0f1f8f055268d8e691fde06f5fe1de, job 149820286825, success. Read job logs: actual HEAD matches commit, Python 3.14.4, Node v24.22.3, Git 2.56.1. Python 26/26 (0.422s), Node 3/3, CLI safe/falsified/unknown and incomplete handoff outputs observed, tracked checkout diff check passed.
- PR run [48737161435](https://github.com/Jorgut/coding-standards-skill/actions/runs/48737161435), job 149820291495, success, all steps completed. This was on the workflow introduction commit's PR event.
- Checkout v4 emitted a deprecated Node 20 runtime warning. Replaced with verified checkout v6 commit d23441a48e516b6c34aea4fa41551a30e30af803. Push run [48737335388](https://github.com/Jorgut/coding-standards-skill/actions/runs/48737335388), commit f15f8cd08ea6bcfc7314e2cb49d5760d8ad52761, job 149820864759, success; checked all step conclusions.
CI only checks the tracked tree with git diff; does not establish no untracked files, host skill loading or independent review. Workflow runtime is runner-provided, not a minimum-version compatibility matrix.

## Read-only real-code pilot: Skill Atlas component library discovery
Pin source ref 3b6aaea269733a68403dbeda63d1978f0b4eaa16 (main as retrieved). Source scripts/component_libraries.py Git blob e235a22553bcfd80c3ea6207cd1cae2ddd814b27; upstream tests/test_component_libraries.py blob f50acfdd260547a71262da3b0f6a589731015453. Both fetched and copied to a local isolated fixture; verified git hash-object equality. No external repository edits.

Local Python 3.13.5: upstream 2/2 tests plus new 3/3 tests, combined 5/5 in 0.030s. Pilot tests blob b36937894194192d11147a75d447f5de2610eb33.
- 512 fixed-seed (624) capability-match cases compared against a separate reference algorithm, including duplicate requested capabilities and input immutability.
- Directory discovery deduplicates repeated roots, excludes configured directory names, sorts results and preserves fixture file bytes.
- Candidate boundary finding ATLAS-PILOT-001: a manifest symlink inside an explicit scan root can point to a manifest outside that root; discovery returns its content. Reproduced on local synthetic paths, no private files accessed. This is a characterization test (it passes when current behavior is reproduced), not a security certification or an agreed defect. The module describes explicitly scoped discovery, but code search did not locate further symlink policy evidence. Confirm whether explicit file symlinks and implicit traversal symlinks should be allowed; if scope confinement is required, add path containment checks and separately authorize a Skill Atlas fix. No remote code changed.

Reproduce in an authorized disposable checkout of Skill Atlas at the above SHA:
```sh
cp /path/to/coding-standards-skill/pilots/skill-atlas/tests/test_beta_pilot.py tests/
python3 -m unittest discover -s tests -p 'test_component_libraries.py' -v
python3 -m unittest discover -s tests -p 'test_beta_pilot.py' -v
```
This pilot is not part of the default standalone Coding Standards CI. It checks actual source code with synthetic inputs, not a full Skill Atlas checkout, production benchmark or proof of all invariants. Do not run arbitrary unreviewed external code.

## Release gates
| Gate | State |
| --- | --- |
| Complete checkout, regression CI, tracked checkout diff | Verified for tested CI commits |
| First real project module properties | Verified within pilot scope |
| Installation and actual triggering on Codex, Claude Code, OpenCode | Pending; executables unavailable locally |
| Independent Code Oracle challenge and real cross-skill receipts | Pending |
| Symlink boundary contract decision | Pending |
| Complete history, real optimization and code reduction | Pending |
| Implementation correspondence and formal proof beyond finite examples | Pending |
| Final security review, dependency/host compatibility and release decision | Pending |

Beta is a candidate stage, not a tagged release. Maintain draft PR, MIT and history; no Main merge, new repo, external repo write, or production deployment.
