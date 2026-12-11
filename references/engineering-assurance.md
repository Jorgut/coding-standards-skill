# Engineering assurance

Status: V2.0-alpha.5 development protocol; includes finite graph checking and optional handoff metadata validation, not a general proof engine.

## Entry and scope
Activate for explicit performance, safe reduction, regression hardening or invariant tasks. Read project instructions, record the base SHA, allowed change scope, workloads, public interfaces and required behavior. For review-only work, report findings without edits. Never modify unrelated repositories, delete user data, deploy, or add dependencies beyond authorization. Use isolated branches and reversible batches. 100x speed and 50% reduction are aspirations, not acceptance gates.

## M01 Performance engineering
Record workload, input size/distribution, versions, hardware, environment, warmup, repetitions and raw results. Measure end-to-end latency/throughput and resource costs as relevant. Profile before changing; identify a bottleneck and hypothesis. Compare baseline and candidate with equivalent data, outputs, environment and workload; include variability and tail latency where relevant. Report regressions, memory/cost trade-offs and absolute values, not just ratios. Repeat tests after each change. Never claim a benchmark that did not run.

## M02 Codebase simplification
Establish tracked production source LOC, file count and dependency baseline; report tests, generated files and vendored assets separately. Inventory exports, public APIs, runtime entry points, reflection, config, migrations, dynamic imports, platform adapters and external consumers. Static findings are candidates only. Remove one bounded set at a time after proving reachability assumptions and checking contract/behavior tests, build and relevant integration paths. Do not replace readable code with compressed syntax or remove safeguards to improve metrics. Stop when marginal benefit or evidence is insufficient.

Use the optional [measurement helper](../docs/alpha2-measurement.md) for explicit process benchmarks and scoped commit LOC counts. It is not a correctness oracle or an automatic deletion tool; execute only trusted commands in authorized isolated environments.

## M03 Historical bug mining
Inspect available commits, PRs, issues, failing tests and release notes, with explicit time/ref/access boundaries. Deduplicate by root cause. For each defect record source, affected version, trigger, expected behavior, reproducibility and disposition. Replay on a safe pre-fix snapshot when feasible; never revert production or expose private logs. Add a targeted regression for every reproducible in-scope defect not covered. For each defect choose a general property if supported, otherwise retain an example/contract test and explain why. Report inaccessible, ambiguous and unreproducible cases in the denominator; no universal coverage claim.

Use the optional [historical defect scanner and ledger](../docs/alpha3-history.md) for candidate discovery and evidence mapping. Keyword matches are hypotheses, not defects; ledger validation is not test execution.

## M04 Property-based testing
Choose properties from contracts independently of implementation: round trips, idempotence, monotonicity, conservation, ordering, isolation, state transitions, or equivalence with a trusted reference. Generate representative inputs including boundaries, invalid values and sequences; avoid discarding most generated cases. Check non-vacuity with a known bad implementation. Record tool/version, generator, runs, seed, minimized counterexample and replay command. Keep deterministic regression examples for discovered failures. Finite samples are not proof. Prefer existing tools; new dependencies require project authorization.

## M05 Invariant discovery
Map inputs, persistent state, transitions, permissions, lifecycle, concurrency, side effects and error paths. Distinguish business contracts, representation invariants, safety and liveness; write each predicate with scope, initial state, transition assumptions and provenance. Check initialization and preservation for each transition. Challenge with boundary inputs, retries, duplicate events, conflicting updates and partial failures. Track candidates, confirmed requirements, falsifications and unknowns. Do not assert that every implicit invariant was found.

## M06 Formal verification
Select the smallest meaningful model or function; document its abstraction and implementation correspondence. Choose exhaustive finite checking, model checking, SMT or theorem proving only when appropriate and available. Record exact model, property, assumptions, bounds, solver/version, command, outcome and counterexample trace. Distinguish sample-tested, finite-domain exhaustive, bounded-model checked, mechanically proved under stated assumptions, falsified and unknown. Timeout/unsupported/unchecked is unknown, not success. A model result does not establish implementation correctness without a refinement or correspondence argument. Replay counterexamples against real code where possible. Escalate contradictory requirements rather than weaken a property.

Use the optional [finite model checker and invariant registry](../docs/alpha4-invariants.md) for explicit state graphs and simple safety predicates. Complete graph checks establish only the supplied model's reachable-state properties. Replay counterexamples against implementation; do not imply liveness, source-level proof, or completeness of the abstraction.

## M07 Mutation and differential tests
Compare against an independently justified reference or previous compatible implementation; explicitly allow intended changes and normalize only nondeterminism justified by the contract. Mutation testing evaluates the test suite, not proof of correctness: distinguish killed, survived, equivalent, invalid and unexecuted mutants; document denominators. Do not delete difficult tests to improve metrics. Use independent review to challenge weak or self-referential oracles.

## M08 Acceptance
Use [evidence records](evidence-records.md). Establish baseline correctness before edits; after each isolated batch rerun relevant checks and preserve failure evidence. Verify public interfaces, security/privacy, performance and behavior within the scoped environment. Report improvement and residual risk honestly. Code Oracle may independently challenge results; Evolith may learn redacted lessons only with its privacy/scope controls; Closeout may reconcile evidence and docs; Skill Atlas may recommend/orchestrate the stack. Each integration is optional and must be verified in the host before claiming execution. No automatic merge, release, or deployment.

For multi-skill tasks, follow [the optional evidence handoff contract](../docs/alpha5-handoff.md). Verify installed versions and actual recipient reports; a metadata-complete packet never establishes evidence authenticity or authorization.

## Tool references (not bundled or installed)
- Node.js profiling: https://nodejs.org/learn/getting-started/profiling
- Google Benchmark: https://github.com/google/benchmark/blob/main/docs/user_guide.md
- Knip reachability: https://knip.dev/explanations/how-knip-works
- fast-check reproducibility: https://fast-check.dev/docs/introduction/why-property-based/
- Stryker mutation outcomes: https://stryker-mutator.io/docs/mutation-testing-elements/mutant-states-and-metrics/
- TLA+ tool scope: https://lamport.org/tla/tools.html

Comparative references: https://github.com/trailofbits/skills (focused property tests and review workflows), https://github.com/alexseif/workflow-agent-skills (simplification and lifecycle workflows). No external skill content copied or installed; license and security review required before adoption.
