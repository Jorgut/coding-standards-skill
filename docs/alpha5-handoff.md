# Alpha.5: multi-skill evidence handoff

Status: PARTIAL. Local metadata contract and regression tests executed; no external agent dispatch, independent review, host loading or recipient execution demonstrated.

## Responsibilities and observed compatibility

| Role | Responsibility | Observed entry and constraint |
| --- | --- | --- |
| Skill Atlas | Route authorized work and record local handoff | [Message protocol](https://github.com/Jorgut/skill-atlas/blob/main/docs/agent-messaging.md), blob eb6e59719af1dafa536c7772bee73ba22c26b2d3. Local file transport; recipient reads and acknowledges manually, no auto-dispatch. |
| Coding Standards | Implement and measure scoped changes | This skill; relevant assurance sections only. |
| Code Oracle | Independent challenge of contracts, diffs, counterexamples and replay evidence | [Work protocol](https://github.com/Jorgut/code-oracle/blob/main/docs/agent-work-protocol.md), blob cb2fb7470e91199fbbd4c9f3650c10a207dda47f. Use review/fix verification; no machine API assumed. |
| Evolith | Extract authorized reusable lessons, preserving project isolation | [README](https://github.com/Jorgut/evolith/blob/main/README.md), blob c61e5134ee57584353873914564d4d9f9e793755. Main still describes legacy continuous-learning Stop hook and install name; verify active branch and host before use. No automatic memory writes. |
| Closeout | Reconcile code, runtime, docs, rules, memory and workspace | [SKILL.md](https://github.com/Jorgut/closeout-skill/blob/main/closeout/SKILL.md), blob 026a1b71bb3e2ae661a5670379b28f9380732bab. Use narrow docs-sync/knowledge/release mode and permission gates. |

These were read from default branches, not verified installed copies. The contract is a proposed interoperability layer in Coding Standards only; other repositories are unchanged. No additional mandatory skill dependency.

## Handoff sequence
1. Pin task, project alias, baseline and candidate commit. Record required checks and limits. Keep artifact files in the authorized project scope and review for secrets. Calculate SHA256 of actual baseline, candidate, regression and limitations evidence files. Keep a separate local mapping from category to file; never put sensitive paths or contents in shared metadata.
2. Use the existing Skill Atlas checkpoint and local message transport if available and authorized. For example, from the target project root, with a verified installed skill path:
```sh
python3 <atlas-skill-root>/scripts/skill_atlas.py message send --project . --task CS-001 --from Codex --to "Claude Code" --summary "Review engineering evidence" --evidence .agent-state/engineering-handoff.json --requires-approval
```
This is a documented command example, not executed here. It queues an intent only. Recipient must read inbox/show and acknowledge under Skill Atlas rules. Use actual actor identities; the metadata packet is not a Skill Atlas envelope. Keep local evidence uncommitted unless explicit approval to publish it.
3. Code Oracle or an independently assigned reviewer challenges test oracles, reproduces failure/fix, inspects gaps and records its own evidence tied to candidate SHA. A role label is not proof of reviewer independence. Evolith only receives redacted lessons after supported host and authorization checks. Closeout reconciles evidence planes and retains pending items.
4. Update each receipt only after obtaining actual role report; if candidate changes, reset receipts and re-evaluate evidence. Never infer loading, delivery, independent review or memory persistence from a file. Record unavailable roles as blocked or skipped; neither equals reported.
5. Run metadata validation. Even a complete five-role packet does not verify artifact bytes, authenticate actors, validate claims, or authorize merge/release. Human review and actual tests remain separate. A standalone project need not use all five roles; the optional all-role packet then remains incomplete, not a product failure.

## Commands and schema
```sh
python3 scripts/handoff.py examples/handoff-pending.json
python3 -m unittest discover -s scripts -v
node --test tests/immutability.test.mjs
```
Version 1 uses strict field names, project/task aliases, 40/64-hex commit IDs, four SHA256 artifact categories, and five role statuses (pending, reported, blocked, skipped) bound to the same candidate. Exit 0 = metadata complete only; 1 = incomplete; 2 = malformed input. No paths/commands/approval fields accepted inside packet. Script reads one explicitly provided JSON file, does not load referenced evidence, execute payloads or invoke agents. Trusted small JSON only; no size limit or duplicate-key rejection yet. Digests and receipts are untrusted assertions until independently checked.

## Executed evidence
Python 3.13.5, Git 2.47.3, Node v22.16.0. Direct git ls-remote failed DNS again; connector content fetched by pinned SHA and reconstructed in isolated local directory. This is not a complete repository checkout.
- Python combined suite: 26/26 passed in 6.717s. Measurement 4, history 6, invariants 8, handoff 8; the handoff suite enumerates all 1024 combinations of 5 roles x 4 statuses and rejects stale receipts, missing role/evidence, invalid status, extra approval and path payloads.
- Node: 3/3 passed (162.41343ms total); exact remote test file with minimal SKILL.md fixture containing the exact sort snippet, 121 finite arrays and 1024 seeded arrays.
- Git blob SHA comparison: measure fcd551bef28e2f94195bd6d707d5741db6859c5b; test_measure 42ad0ece39a1ee61766dc639964e2c6442352b25; history d74e5922ea8bffcec072e99984747cb35643c9c0; test_history 82f541a7718f5d97bd7c86862a59f08490f5c0f1; invariants 1998a4189536b90dea6d74058507b839b382cb7f; test_invariants e431aa5dec28233cd05e4b6621eeda6bd52413d9; handoff dd4e753da25261e67dee8b127fd9048826b46194; test_handoff 2297382c1fa129d191ba8a5d7d6571ca2c191b37; immutability 1402f07ab7d1018635c04b583c258effb48deffd. All nine match remote blobs.
- Synthetic pending packet CLI: exit 1, missing regression artifact and four unreported roles, evidence_verified false, release_authorized false. Example blob 87b5676b556e9b749553334ed08e96ecd0553bfa. Placeholder digests/SHAs are not real evidence.

## Beta gates
Complete checkout and CI; verify actual hosts and installed versions, receive independent review, exercise a real project with approved workloads, check artifact integrity and privacy, then close out pending gates. No claim of production speedup, full history, general proof, verified integrations or release approval.
