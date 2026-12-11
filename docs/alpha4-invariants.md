# Alpha.4: invariant discovery and finite model checking

Status: PARTIAL. Tested explicit finite-state safety checker; no automatic source-level invariant inference, implementation correspondence proof, liveness checking or SMT/theorem proving.

## Workflow
1. Map state, actors, authorization, transitions, error handling, retry/concurrency and external effects. Find candidate invariants from requirements and real defects; classify safety versus liveness. Reject assumptions contradicted by requirements.
2. Register each invariant with source, predicate, domain, initial states, transitions, assumptions, model correspondence, evidence and status. Use the example registry as a template. Review initialization and preservation.
3. Encode a finite explicit graph in JSON: states maps identifiers to fields, initial lists initial IDs, edges lists from/to/action, invariants lists id/field/op/value. Supported predicates are eq/ne for exact scalar bool/int/string types, ge/le for integers. No executable predicates, network calls or automatic source modification.
4. Run checker. Breadth-first search visits reachable states, terminates on cycles and returns a shortest transition-count counterexample per violated rule. A state budget with an unexplored frontier yields unknown for unviolated rules. Known failures remain falsified. Complete means exhaustive only for the supplied reachable finite graph, not the real system.
5. Replay counterexamples in actual code, establish abstraction correspondence, or use independently reviewed SMT/model-checking/theorem-proving tools for richer properties. Record unsupported results and assumptions explicitly. Never label missing model transitions as a proof.

## Commands
```sh
python3 -m unittest discover -s scripts -p 'test_invariants.py' -v
python3 scripts/invariants.py examples/balance-safe.json
python3 scripts/invariants.py examples/balance-unsafe.json
python3 scripts/invariants.py examples/balance-unsafe.json --max-states 1
```
Exit 0 = complete finite graph with no violations; 1 = violation (or input/runtime error; inspect JSON and stderr); 2 = budget exhaustion without detected violation (or argument parsing error). Model SHA256 is canonical Python JSON serialization, not a file hash. State budget bounds traversal, not input size or memory; use trusted small models. Malformed models fail rather than produce a pass.

## Actual execution
Python 3.13.5: 8/8 unit tests passed (0.017 s), including 200 seeded graphs compared with independent fixed-point reachability, cycle handling, unreachable failure states, shortest counterexample, initial failure, budget exhaustion, retained falsification, malformed transition/type/duplicate invariant. Tests confirmed input model unchanged.
Local Git blob hashes match remote source 1998a4189536b90dea6d74058507b839b382cb7f and test e431aa5dec28233cd05e4b6621eeda6bd52413d9.
CLI fixture results (synthetic, not a banking product):
- Safe: 2 reachable of 3 declared, complete, BAL-001 finite-model-checked, exit 0; canonical model SHA256 7cbe744f8c4761d7266d984c24df3a2871b2d98ff02791b2bd2e83b55ba82fee.
- Unsafe: 3 reachable, complete, BAL-001 falsified, shortest trace funded -> empty -> overdrawn, balance -1, exit 1; SHA256 9da8f27cee824ba23e9eb2b01da147eb242fc3353a3f2ea37de012084903e4be.
- Unsafe with max-states 1: 1 visited, 1 frontier, unknown, exit 2.
Local fixture blobs: safe a9c98eafe7276d2904327be2e31c0bf69ffd7534; unsafe ebd263d17c8bba4c0b504af8ece9307385e7aeb6.
Direct git ls-remote retry failed DNS; full checkout, prior suites rerun together, host validation and real product pilot remain unverified. No other repo changed, no merge/release.

## Next gates
Strengthen schema and resource handling, integrate evidence handoff, independently review model completeness, verify real implementation with counterexample replay, choose proof method by domain. No universal invariant discovery or general formal proof claim.
