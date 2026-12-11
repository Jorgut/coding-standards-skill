# Evidence records

Use local project-owned records; redact secrets, customer data and private history before sharing. These templates are descriptive, not a claim of automated collection.

## Run manifest
- Run ID, base/candidate commit, scope, authorization, environment, versions, commands, exit status, raw output location.
- Expected behavior, baseline tests, untested surfaces, known failures.
- Review author/agent and independence status.

## Benchmark record
Workload | metric/unit | baseline raw samples | candidate raw samples | summary/variation | absolute change | ratio | resource trade-offs | result status.

Use baseline/candidate for lower-is-better measurements, candidate/baseline for higher-is-better. Zero or missing denominator: ratio undefined. Report environment and measurement uncertainty.

## Reduction record
Component | baseline/candidate tracked production LOC | excluded categories | reachability evidence | protected contracts | checks | rollback commit | status.

## Historical defects
ID/source | root cause | scope | trigger | intended behavior | pre-fix reproduction | test/property ID | current replay result | disposition.
Dispositions: verified regression, verified property, already covered, unreproducible, inaccessible, out of scope, pending. Report all observed candidates and search coverage. Do not silently omit failures.

## Invariant registry
ID | contract/source | predicate | domain | assumptions | init/preservation | test/proof artifact | model correspondence | bounds | counterexample | status.
Statuses: candidate, sample-tested, finite-domain exhaustive, bounded-model checked, mechanically proved under assumptions, falsified, unknown. Never relabel missing proof as verified.

## Decision and acceptance
- PASS: required checks executed successfully with evidence, no unresolved scoped regression and compatible contracts.
- PARTIAL: known limits or missing required evidence; not final acceptance.
- FAIL: failed required check or unresolved regression.
- BLOCKED: essential permission, dependency, runtime or specification missing.

For each objective report measured results or explicit unknown, actual command outputs, risks, next action and rollback path. The aspirational speedup and reduction figures do not override quality gates.
